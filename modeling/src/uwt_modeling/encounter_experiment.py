"""Reproduce the preliminary UWT encounter check from a CTTC survey."""

from __future__ import annotations

import argparse
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import io
from itertools import combinations
import json
from math import sqrt
from pathlib import Path

import numpy as np

from . import uwb
from .encounter import choose_anchor, compatible, encounter, mirror_positions

SEED = 2026122203
GROUPS = ("arbitrary", "apparent", "intersecting", "parallel")
SHIFT = np.array([8192., -16384., 32768.])
DRIFT = np.array([.5, -1., .25])
TURN = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
WINDOW = np.array([0., 8.])


def pairs():
    rng = np.random.Generator(np.random.PCG64(SEED))
    for name in GROUPS:
        for i in range(256):
            sizes = rng.integers(1, 9, size=2) / 16
            paths = rng.integers(-128, 129, size=(2, 2, 3)) / 16
            if name in ("intersecting", "apparent"):
                paths[1, 1] = paths[0].sum(axis=0) - paths[1, 0]
                if name == "apparent":
                    paths[1, :, 2] = paths[0, :, 2] + 2
            elif name == "parallel":
                paths[1] = paths[0] + [sizes.sum() + (i % 2) / 2, 0., 0.]
            yield name, i, paths, sizes


def rational(paths, sizes):
    """Fit squared ranges at three times using exact rational arithmetic."""
    p, q = [[[Fraction(float(v)) for v in row] for row in line] for line in paths]

    def at(line, s):
        return [a * (1 - s) + b * s for a, b in zip(*line)]

    def squared(s):
        return sum((x - y)**2 for x, y in zip(at(p, s), at(q, s)))

    start, mid, end = (squared(t) for t in (0, Fraction(1, 2), 1))
    a = 2 * (start + end - 2 * mid)
    b = end - start - a
    t = min(1, max(0, -b / (2 * a))) if a else 0
    separation = squared(t)
    width = sum(Fraction(float(v)) for v in sizes)
    centres = np.array([at(p, t), at(q, t)], dtype=float)
    return {"time_s": float(8 * t), "centres_m": centres, "midpoint_m": centres.mean(axis=0),
            "distance_m": sqrt(separation), "clearance_m": sqrt(separation) - float(width),
            "all_times": a == 0, "contact": separation <= width**2}


def shifted(paths, sizes):
    """Compute in a translated, rotated and drifting frame. Return lab units."""
    coordinates = (paths - SHIFT - WINDOW[:, None] * DRIFT) @ TURN.T
    result = encounter(coordinates, sizes, WINDOW + 1024)
    for key, dim in [("space", 3), ("screen", 2)]:
        item = result[key]
        item["time_s"] -= 1024
        for field in ("centres_m", "midpoint_m"):
            item[field] = (np.asarray(item[field]) @ TURN[:dim, :dim] +
                           SHIFT[:dim] + DRIFT[:dim] * item["time_s"])
    return result


def check_event(ref, event):
    for key in ("all_times", "contact"):
        if ref[key] != event[key]:
            raise ArithmeticError(f"{key} changed")
    errors = {k: float(np.max(np.abs(np.asarray(event[k]) - ref[k])))
              for k in ("time_s", "centres_m", "midpoint_m", "distance_m", "clearance_m")}
    if not all(v < 1e-8 for v in errors.values()):
        raise ArithmeticError(errors)
    return errors


def flight_panel():
    rows, counts = [], {}
    worst = {"rational": {}, "frame": {}}
    for name, i, paths, sizes in pairs():
        result = encounter(paths, sizes, WINDOW)
        moved = shifted(paths, sizes)
        row = {"group": name, "index": i, "radius_a_m": sizes[0], "radius_b_m": sizes[1]}
        for key, dim in [("space", 3), ("screen", 2)]:
            reference = rational(paths[:, :, :dim], sizes)
            direct = result[key]
            for label, other in [("rational", reference), ("frame", moved[key])]:
                for field, err in check_event(other, direct).items():
                    worst[label][field] = max(worst[label].get(field, 0.0), err)
            for metric in ("time_s", "distance_m", "clearance_m", "contact", "all_times"):
                row[key + "_" + metric] = direct[metric]
            for axis, value in zip("xyz", direct["midpoint_m"]):
                row[key + "_" + axis + "_m"] = value
        rows.append(row)
        group = counts.setdefault(name, {"pairs": 0, "apparent_only": 0, "contact": 0, "all_times": 0})
        group["pairs"] += 1
        group["apparent_only"] += int(result["apparent_only"])
        for key in ("contact", "all_times"):
            group[key] += int(result["space"][key])
    paths = np.array([[[-2., 0., 0.], [2., 0., 0.]], [[0., -2., 2.], [0., 2., 2.]]])
    crossing = encounter(paths, [.25, .5], WINDOW)
    paths[1, :, 2] -= 2.
    displaced = encounter(paths, [.25, .5], WINDOW)
    if not crossing["apparent_only"] or not displaced["space"]["contact"]:
        raise ArithmeticError("one-body displacement must change the event")
    return rows, {"groups": counts, "max_abs_difference": worst,
                  "apparent_crossing": crossing, "lower_second_by_2m": displaced}


def score_options(positions, truth, hidden, options, bound):
    """Each member of options gets one reading under each prescribed error."""
    target = np.linalg.norm(hidden - truth)
    correct = np.linalg.norm(positions - truth, axis=1) <= 1e-8
    if not correct.any():
        raise ArithmeticError("initial reconstruction lost the true position")
    estimates = np.linalg.norm(positions - hidden, axis=1)
    distinct = np.linalg.norm(positions[0] - positions[1]) > 1e-7
    errors = bound * np.array([-1., -.5, 0., .5, 1.]) if bound else np.array([0.])
    outcomes = []
    for point in options:
        readings = np.linalg.norm(point - truth) + errors
        keep = compatible(positions, point, readings, bound)
        if not np.all(keep[:, correct].any(axis=1)):
            raise ArithmeticError("extra reading excluded the true position")
        # For one or two retained ranges the mean equals their midpoint.
        estimate = (keep @ estimates) / keep.sum(axis=1)
        outcomes.append([np.mean(np.abs(estimate - target)), np.mean(keep.all(axis=1) & distinct)])
    return np.array(outcomes), [abs(estimates.mean() - target), float(distinct)]


def anchor_panel(walls, tag):
    labels = sorted(k for k in walls if k.startswith("WALL"))
    if len(labels) != 10:
        raise ValueError("expected ten labelled wall locations")
    rows, omitted = [], []
    for triple in combinations(labels, 3):
        base = np.stack([walls[k] for k in triple])
        if np.linalg.norm(np.cross(*tuple(base[1:] - base[0]))) < 1e-8:
            omitted.append(triple)
            continue
        positions = mirror_positions(base, np.linalg.norm(base - tag, axis=1))
        others = [k for k in labels if k not in triple]
        for hidden in others:
            ids = [k for k in others if k != hidden]
            options = np.stack([walls[k] for k in ids])
            selected = choose_anchor(base, options)
            for bound in (0, 2, 10):
                outcomes, baseline = score_options(positions, tag, walls[hidden], options, bound / 100)
                row = {"initial": "+".join(triple), "hidden": hidden,
                       "selected": ids[selected], "bound_cm": bound}
                for policy, (error, ambiguity) in [("directed", outcomes[selected]),
                                                    ("random", outcomes.mean(axis=0)),
                                                    ("none", baseline)]:
                    row[policy + "_error_m"] = float(error)
                    row[policy + "_ambiguous"] = float(ambiguity)
                rows.append(row)
    metrics = [k for k in rows[0] if k.endswith(("_error_m", "_ambiguous"))]
    means = {str(b): {k: float(np.mean([v[k] for v in rows if v["bound_cm"] == b]))
                      for k in metrics} for b in (0, 2, 10)}
    primary = means["2"]
    passed = all(primary["directed_" + k] < primary["random_" + k] for k in ("error_m", "ambiguous"))
    return rows, {"omitted_collinear": omitted, "masks_per_bound": len(rows) // 3,
                  "means_by_bound_cm": means, "improved_at_2cm": passed}


def table(path, rows):
    with path.open("xb") as stream, gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as gz:
        with io.TextIOWrapper(gz, encoding="utf-8", newline="") as csv_text:
            writer = csv.DictWriter(csv_text, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return sha256(path.read_bytes()).hexdigest()


def run(directory, out):
    manifest = uwb.MANIFEST.read_bytes()
    if sha256(manifest).hexdigest() != uwb.MANIFEST_HASH:
        raise ValueError("unexpected survey manifest")
    digest, filename = next(entry.split("  ", 1) for entry in manifest.decode().splitlines()
                            if entry.endswith(".xlsx"))
    workbook = directory / filename
    if sha256(workbook.read_bytes()).hexdigest() != digest:
        raise ValueError("unexpected CTTC workbook")
    flights, encounter_summary = flight_panel()
    masks, query_summary = anchor_panel(*uwb.survey(workbook))
    out.mkdir(exist_ok=False)
    report = {"kind": "preliminary", "source": "10.5281/zenodo.5996710", "survey_sha256": digest,
              "seed": SEED, "encounters": encounter_summary, "queries": query_summary,
              "sha256": {"encounters.csv.gz": table(out / "encounters.csv.gz", flights),
                         "queries.csv.gz": table(out / "queries.csv.gz", masks)}}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) +
                                     "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.data, args.out), indent=2))
