"""Cross-check all survey bounds in coordinates and radio predictions from raw medians."""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import hypot, sqrt
from pathlib import Path
from statistics import mean, median

import libarchive
import numpy as np
from numpy.linalg import norm
import openpyxl


def bounds(points, target, edge):
    # Reference coordinates are used only in this audit. Project the endpoints
    # directly into the affine span of each intact common reference set.
    x, y = points[list(target)]
    others = set(range(5)) - set(target)
    groups = [others - edge]
    if edge and not edge.intersection(target):
        groups = [others - {v} for v in edge]
    lower, upper = [], []
    for group in groups:
        ref = points[sorted(group)]
        a = ref[1:] - ref[0]
        projection = np.linalg.pinv(a, rcond=1e-10) @ a
        px, py = (projection @ (u - ref[0]) + ref[0] for u in (x, y))
        d = norm(px - py)
        h, k = norm(px - x), norm(py - y)
        lower.append(hypot(d, h - k))
        upper.append(hypot(d, h + k))
    return max(lower), min(upper)


def prediction(points, left, right):
    proposals = []
    for a, b, c, _ in permutations(points):
        d = norm(a - b)
        # Sum/difference coordinates turn the feasibility wedge into a box.
        u = max(d, left + right)
        v = np.clip(left - right, -d, d)
        rms = hypot(u - left - right, v - left + right) / 2
        # Heron's formula for the distance of the tag from AB.
        h = sqrt(max(0, (u * u - d * d) * (d * d - v * v))) / (2 * d)
        foot = a + (b - a) * ((1 + u * v / (d * d)) / 2)
        axis = (b - a) / d
        offset = norm(np.cross(c - a, axis))
        along = (c - foot) @ axis
        proposals.append(
            (rms, (hypot(along, offset + h) + hypot(along, offset - h)) / 2)
        )
    best = min(score for score, _ in proposals)
    keep = [pred for score, pred in proposals if score <= best + 1e-9]
    return best, len(keep), median(keep)


def main(data, report):
    if not __debug__:
        raise RuntimeError("enable assertions")
    root = Path(__file__).resolve().parent
    inputs = set()
    for line in (root.parent / "uwb/SHA256SUMS").read_text().splitlines():
        digest, file = line.split("  ", 1)
        assert sha256((data / file).read_bytes()).hexdigest() == digest
        inputs.add(file)
    book = openpyxl.load_workbook(
        data / "Anchor and tag nodes coordinates.xlsx", read_only=True, data_only=True
    )
    raw = list(book.active.values)
    book.close()
    points = {
        r[0]: np.array(r[1:4], dtype=float)
        for r in raw
        if isinstance(r[0], str) and r[0].startswith(("WALL", "FLOOR"))
    }
    tag = points["FLOOR7"] + [0, 0, raw[14][2]]
    layouts = {
        "A2": "1d,1c,1b,7",
        "A4": "1d,1c,1b,1a",
        "B": "1c,3,5,6",
        "D": "1c,1b,2,6",
    }
    layouts.update(C1=layouts["A2"], C2=layouts["A4"])

    def anchors(layout):
        return [points["WALL" + w] for w in layout.split(",")]

    survey = report["survey_cases"]
    expected = {
        (layout, (x, 4), e)
        for layout in set(layouts.values())
        for x in range(4)
        for e in [(), *combinations(range(5), 2)]
        if e != (x, 4)
    }
    assert len(survey) == len(expected) == 160
    geo_errors = []
    for row in survey:
        xyz = np.array([*anchors(row["layout"]), tag])
        target = tuple(row["hidden"])
        edge = tuple(row["removed"] or ())
        expected.remove((row["layout"], target, edge))
        lo, hi = bounds(xyz, target, set(edge))
        truth = norm(xyz[target[0]] - xyz[target[1]])
        assert (abs(hi - lo) < 1e-10) == row["unique"]
        geo_errors.extend(
            [
                abs(lo - row["min_m"]),
                abs(hi - row["max_m"]),
                abs(truth - row["target_m"]),
                abs((lo + hi) / 2 - row["midpoint_m"]),
            ]
        )
    assert max(geo_errors) < 1e-10
    captures = defaultdict(list)
    for row in report["radio_cases"]:
        captures[row["file"]].append(row)
    assert len(captures) == 47
    radio_errors, scores = [], defaultdict(list)
    for file, rows in captures.items():
        assert file in inputs
        groups = defaultdict(list)
        with libarchive.file_reader(str(data / file)) as rar:
            lines = b"".join(next(iter(rar)).get_blocks()).decode("ascii").splitlines()
        for line in csv.reader(lines):
            if line:
                groups[line[5]].append(float(line[6]) / 100)
        ranges = [median(groups[k]) for k in sorted(groups)]
        scenario = rows[0]["scenario"]
        assert "Scenario" + scenario + "_" in file and len(ranges) == 4
        assert sorted((r["hidden"], r["removed"]) for r in rows) == list(
            permutations(range(4), 2)
        )
        for row in rows:
            assert row["scenario"] == scenario
            pair = [
                v
                for i, v in enumerate(ranges)
                if i not in (row["hidden"], row["removed"])
            ]
            rms, tied, mapped = prediction(anchors(layouts[scenario]), *pair)
            assert tied == row["tied"]
            radio_errors.append(abs(rms - row["visible_rms_m"]))
            for name, value in (("mapped", mapped), ("no_map", mean(pair))):
                error = abs(value - ranges[row["hidden"]])
                radio_errors.extend(
                    [abs(value - row[name + "_m"]), abs(error - row[name + "_error_m"])]
                )
                scores[scenario, name].append(error)
    for name, score in report["radio"]["macro_mae_m"].items():
        radio_errors.append(abs(score - mean(mean(scores[s, name]) for s in layouts)))
    assert max(radio_errors) < 1e-6
    print(
        "160 survey masks, 564 radio masks. Max discrepancies (m)",
        max(geo_errors),
        max(radio_errors),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument(
        "--report", type=Path, default=Path(__file__).with_name("report.json")
    )
    args = parser.parse_args()
    main(args.data, json.loads(args.report.read_text()))
