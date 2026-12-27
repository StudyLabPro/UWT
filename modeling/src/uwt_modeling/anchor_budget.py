"""Compare an extra anchor with a repeat on a disjoint labelled UWB panel."""

import argparse
import csv
import hashlib
import json
import zipfile
from itertools import combinations, islice
from pathlib import Path

import numpy as np

from .reconstruction import distances, range_extremes

TOL = 1e-6
SELECTION = "2dc72b0e55b705e5ec7512d1c3f059f4b6766fac71a66a3fb9de540a46123904"
ARMS = ("extra", "repeat", "extra_median", "repeat_median")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def select(members):
    """Select positions before opening any range measurements."""
    result = []
    for room in range(4):
        root = f"data_set/raw_data/environment{room}/data/"
        paths = {p.rsplit("/", 1)[0] for p in members
                 if p.startswith(root) and p.endswith("/ch1_A1.csv")}
        if len(paths) < 12:
            raise ValueError("incomplete archive")
        result.extend(sorted(paths, key=lambda p: digest(p.split("/")[-1].encode()))[:12])
    return result


def extract(archive, dest):
    with zipfile.ZipFile(archive) as stream:
        names = set(stream.namelist())
        for path in select(stream.namelist()):
            for index in range(1, 9):
                name = f"{path}/ch1_A{index}.csv"
                target = dest / name
                if not target.resolve().is_relative_to(dest.resolve()):
                    raise ValueError("invalid member name")
                target.parent.mkdir(parents=True, exist_ok=True)
                if name in names:
                    target.write_bytes(stream.read(name))
                elif target.exists():
                    raise ValueError("unexpected stale member")


def read_site(folder):
    anchors, blocks = [], []
    tag = None
    for index in range(1, 9):
        with (folder / f"ch1_A{index}.csv").open() as stream:
            if next(stream, "").strip() != "v1.1":
                raise ValueError("version")
            reader = csv.reader(stream)
            header = next(reader, [])
            # Zenodo 8280736, Data format: some v1.1 headers omit RANGE,
            # but the field is always present between NLOS and FP_INDEX.
            if header[8:10] == ["NLOS", "FP_INDEX"]:
                header.insert(9, "RANGE")
            if header[8:11] != ["NLOS", "RANGE", "FP_INDEX"]:
                raise ValueError("unexpected header")
            rows = list(islice(csv.DictReader(stream, fieldnames=header), 10))
        if len(rows) != 10 or any(row.get("FP_INDEX") is None for row in rows):
            raise ValueError("missing block")
        xyz = np.array([[float(row[axis + "_" + key]) for key in ("TAG", "ANCHOR")
                         for axis in "XYZ"] for row in rows])
        if not np.isfinite(xyz).all() or not (xyz == xyz[0]).all():
            raise ValueError("inconsistent coordinates")
        if tag is not None and not np.array_equal(tag, xyz[0, :3]):
            raise ValueError("inconsistent tag")
        tag = xyz[0, :3]
        anchors.append(xyz[0, 3:])
        if index < 8:
            blocks.append([float(row["RANGE"]) for row in rows])
    return np.array(anchors), np.array(blocks), tag


def choose(anchors):
    if anchors.shape != (8, 3) or not np.isfinite(anchors).all():
        raise ValueError("eight anchor locations required")

    def normal(ids):
        a, b, c = anchors[list(ids)]
        return np.cross(b - a, c - a)

    triangle = max(combinations(range(7), 3), key=lambda ids: np.linalg.norm(normal(ids)))
    axis = normal(triangle)
    if np.linalg.norm(axis) < TOL:
        raise ValueError("collinear anchors")
    offsets = (anchors - anchors[triangle[0]]) @ (axis / np.linalg.norm(axis))
    fourth = max((i for i in range(7) if i not in triangle), key=lambda i: abs(offsets[i]))
    return list(triangle), fourth, offsets


def predict(anchors, samples):
    """No tag coordinates or target radio samples enter the estimator."""
    base, fourth, offsets = choose(anchors)
    if samples.shape != (7, 10):
        raise ValueError("invalid radio sample")
    start = samples[base, :5]
    bought = np.r_[start.ravel(), samples[base[0], 5:], samples[fourth, :5]]
    if not np.isfinite(bought).all() or np.any(bought <= 0):
        raise ValueError("invalid radio sample")
    observed = np.median(start, axis=1)
    repeat = observed.copy()
    repeat[0] = np.median(samples[base[0]])
    extra = samples[fourth, :5]

    def candidates(target, ranges):
        fit = range_extremes(distances(anchors[base + [target]]), ranges)
        return np.array([fit["min_m"], fit["max_m"]])

    probe = candidates(fourth, observed)
    discrepancy = abs(probe - np.median(extra))
    resolved = abs(offsets[fourth]) > TOL and abs(discrepancy[1] - discrepancy[0]) > TOL
    target = candidates(7, observed)
    other = candidates(7, repeat)
    branch = int(np.argmin(discrepancy)) ^ int(offsets[fourth] * offsets[7] < 0)
    estimates = {
        "extra": float(target[branch] if resolved else target.mean()),
        "repeat": float(other.mean()),
        "extra_median": float(np.median(np.r_[start.ravel(), extra])),
        "repeat_median": float(np.median(np.r_[start.ravel(), samples[base[0], 5:]])),
    }
    geometry = {"repeat": bool(np.ptp(other) <= TOL),
                "extra": bool(resolved or np.ptp(target) <= TOL)}
    return estimates, geometry


def score(anchors, samples, tag):
    guesses, _ = predict(anchors, samples)
    actual = np.linalg.norm(anchors - tag, axis=1)
    ideal = np.repeat(actual[:7, None], 10, axis=1)
    reference, unique = predict(anchors, ideal)
    base, fourth, offsets = choose(anchors)
    # Independent diagnostic in coordinates. Reflection preserves the base ranges.
    a, b, c = anchors[base]
    normal = np.cross(b - a, c - a)
    mirror = tag - 2 * np.dot(tag - a, normal) * normal / np.dot(normal, normal)
    delta = abs(np.linalg.norm(anchors - mirror, axis=1) - actual)
    direct = {"repeat": bool(delta[7] <= TOL),
              "extra": bool(delta[7] <= TOL or delta[fourth] > TOL)}
    if direct != unique or any(unique[arm] and abs(reference[arm] - actual[7]) > TOL
                                for arm in direct):
        raise ArithmeticError("projection disagrees with explicit reflection")
    return {"triangle": [x + 1 for x in base], "fourth": fourth + 1,
            "height_m": float(abs(offsets[fourth])), "unique_exact": unique,
            "error_m": {name: float(abs(value - actual[7])) for name, value in guesses.items()}}


def summarize(sites):
    good = [r for r in sites if "error_m" in r]
    differences = np.array([r["error_m"]["extra"] - r["error_m"]["repeat"] for r in good])
    return {"sites": len(sites), "refusals": len(sites) - len(good),
            "wins": int(sum(differences < -TOL)), "losses": int(sum(differences > TOL)),
            "ties": int(sum(abs(differences) <= TOL)),
            "unique_exact": {a: sum(r["unique_exact"][a] for r in good) for a in ARMS[:2]},
            "mae_m": {a: float(np.mean([r["error_m"][a] for r in good])) if good else None
                      for a in ARMS}}


def run(data):
    selected = sorted(p.relative_to(data).as_posix()
                      for p in data.glob("data_set/raw_data/environment[0-3]/data/*") if p.is_dir())
    if digest("\n".join(selected).encode()) != SELECTION:
        raise ValueError("unexpected positions for Zenodo 8280736")
    manifest, cases, rooms = {}, {}, []
    for room in range(4):
        root = data / f"data_set/raw_data/environment{room}/data"
        positions = sorted(p for p in root.iterdir() if p.is_dir())
        if len(positions) != 12:
            raise ValueError("expected exactly twelve selected positions per room")
        results = []
        for folder in positions:
            for file in sorted(folder.glob("ch1_A?.csv")):
                manifest[file.relative_to(data).as_posix()] = digest(file.read_bytes())
            try:
                result = score(*read_site(folder))
            except (FileNotFoundError, ValueError) as exc:
                result = {"refused": "missing file" if isinstance(exc, FileNotFoundError) else str(exc)}
            cases[folder.relative_to(data).as_posix()] = result
            results.append(result)
        rooms.append(summarize(results))
    main = [rooms[i] for i in [0, 2, 3]]
    summary = summarize([row for path, row in cases.items() if "/environment1/" not in path])
    errors = {a: float(np.mean([s["mae_m"][a] for s in main]))
              if all(s["mae_m"][a] is not None for s in main) else None for a in ARMS}
    passed = not summary["refusals"] and errors["extra"] <= .95 * min(
        errors["repeat"], errors["extra_median"])
    return {"protocol": "anchor-budget-v1", "improvement": passed, "main": summary,
            "equal_room_mae_m": errors, "rooms": rooms, "cases": cases, "sha256": manifest}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.archive:
        extract(args.archive, args.data)
    report = run(args.data)
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(report["main"], report["equal_room_mae_m"], report["improvement"])
