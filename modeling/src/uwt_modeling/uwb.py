"""Blind reconstruction of CTTC UWB range multisets. See papers/notes/uwb."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from time import sleep
from urllib.parse import quote
from urllib.request import urlopen

import numpy as np


# Wall labels transcribed from the CTTC README, figures 2–5. Scoring only.
WALLS = {"A1": ("1c", "3", "6"), "A3": ("1c", "1b", "7"),
         "A2": ("1d", "1c", "1b", "7"), "A4": ("1d", "1c", "1b", "1a"),
         "B": ("1c", "3", "5", "6"), "C1": ("1d", "1c", "1b", "7"),
         "C2": ("1d", "1c", "1b", "1a"), "D": ("1c", "1b", "2", "6")}
SPLITS = {"development": ("A1", "A3"), "held_out": ("A2", "A4", "B", "C1", "C2", "D")}
MANIFEST = Path(__file__).resolve().parents[3] / "papers/notes/uwb/SHA256SUMS"
MANIFEST_HASH = "f47308539c6d0ae9434defdebdf99232131e735789e6ab0fa52d89fd21fecee5"


def inputs(directory, download):
    """Only the frozen 64-file record. Never extract archive paths to disk."""
    manifest = MANIFEST.read_bytes()
    if sha256(manifest).hexdigest() != MANIFEST_HASH:
        raise ValueError("unexpected CTTC manifest")
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for line in manifest.decode().splitlines():
        digest, name = line.split("  ", 1)
        path = directory / name
        if not path.exists() and download:
            url = f"https://zenodo.org/api/records/5996710/files/{quote(name)}/content"
            with urlopen(url, timeout=35) as response:
                data = response.read(1_000_000)
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"download mismatch for {name}")
            path.write_bytes(data)
            sleep(1)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"checksum mismatch for {name}")
        paths.append(path)
    return paths


def csv_rows(path):
    import libarchive

    with libarchive.file_reader(str(path)) as archive:
        iterator = iter(archive)
        entry = next(iterator)
        if entry.pathname != path.with_suffix(".csv").name or not 0 < entry.size < 2_000_000:
            raise ValueError(f"unexpected archive member in {path.name}")
        data = b"".join(entry.get_blocks())
        if next(iterator, None) is not None:
            raise ValueError(f"multiple members in {path.name}")
    return data.decode("ascii").splitlines()


def groups(rows):
    """Keep only radio id and centimetres. Never read tag positions or quality."""
    ranges = defaultdict(list)
    rejected = 0
    for row in rows:
        if not row.strip():
            continue
        fields = row.split(",")
        if len(fields) != 11 or not fields[5]:
            raise ValueError("malformed CTTC record")
        value = float(fields[6]) / 100
        if not np.isfinite(value) or value <= 0:
            rejected += 1
        else:
            ranges[fields[5]].append(value)
    return [np.asarray(ranges[k]) for k in sorted(ranges)], rejected


def estimate(samples, index):
    """No target, layout, filename or radio identifiers are estimator features."""
    if not samples:
        raise ValueError("no usable radio")
    rng = np.random.Generator(np.random.PCG64(index))
    values = np.concatenate(samples)
    splits = np.cumsum([len(x) for x in samples[:-1]])
    null = [np.split(rng.permutation(values), splits) for _ in range(20)]
    return {"q10": [[np.quantile(x, .1) for x in samples]],
            "median": [[np.median(x) for x in samples]],
            "mean": [[np.mean(x) for x in samples]],
            "shuffled": [[np.quantile(x, .1) for x in draw] for draw in null]}


def survey(workbook):
    """Read the fixed total-station survey and tripod offset in metres."""
    import openpyxl

    book = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    try:
        rows = list(book.active.values)
    finally:
        book.close()
    point = {r[0]: np.array(r[1:4], dtype=float) for r in rows[2:13]}
    tag = point["FLOOR7"] + [0., 0., rows[14][2]]
    return point, tag


def reference(workbook):
    point, tag = survey(workbook)
    return {s: [np.linalg.norm(point["WALL" + w] - tag) for w in walls]
            for s, walls in WALLS.items()}


def losses(target, predictions):
    """Average *after* matching each draw. Units are metres throughout."""
    t = np.sort(target)
    result = {}
    for name, draws in predictions.items():
        x = np.sort(draws, axis=1)
        if x.shape[1] != len(t) or not np.isfinite(x).all() or not np.isfinite(t).all():
            raise ValueError("nonfinite or incomplete multiset")
        result[name] = float(np.mean(np.abs(x - t)))
    return result


def aggregate(rows):
    def average(values):
        return {k: float(np.mean([r[k] for r in values])) for k in values[0]}

    by_scenario = {}
    for scenario in WALLS:
        selected = [r for r in rows if r["scenario"] == scenario]
        complete = [r["mae_m"] for r in selected if r["mae_m"] is not None]
        by_scenario[scenario] = {"files": len(selected), "complete": len(complete),
                                 "mae_m": average(complete) if complete else None}
    macro = {}
    for split, names in SPLITS.items():
        values = [by_scenario[s]["mae_m"] for s in names]
        macro[split] = average(values) if all(values) else None
    held = macro["held_out"]
    covered = len(rows) == 62 and all(r["mae_m"] is not None for r in rows)
    passed = bool(covered and held and held["q10"] <= .95 * held["median"]
                  and held["q10"] < held["shuffled"])
    return {"per_scenario": by_scenario, "macro_mae_m": macro, "passed": passed,
            "coverage_complete": covered, "files": len(rows),
            "used": sum(r["used"] for r in rows), "rejected": sum(r["rejected"] for r in rows)}


def run(paths):
    captures = []
    for index, path in enumerate(p for p in paths if p.suffix == ".rar"):
        samples, rejected = groups(csv_rows(path))
        predictions = estimate(samples, index) if samples else None
        captures.append((path.name, len(samples), sum(map(len, samples)), rejected, predictions))
    # All predictions fixed before reading any reference coordinate.
    targets = reference(next(p for p in paths if p.suffix == ".xlsx"))
    rows = []
    for name, count, used, rejected, predictions in captures:
        scenario = name.split("_")[1].removeprefix("Scenario")
        target = targets[scenario]
        error = losses(target, predictions) if count == len(target) else None
        rows.append({"file": name, "scenario": scenario, "used": used,
                     "rejected": rejected, "radios": count, "mae_m": error})
    return {"record": "10.5281/zenodo.5996710", "input_manifest_sha256": MANIFEST_HASH,
            "summary": aggregate(rows), "captures": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--download", action="store_true", help="Fetch missing files from Zenodo")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    report = run(inputs(args.directory, args.download))
    with args.out.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(report["summary"], indent=2))
