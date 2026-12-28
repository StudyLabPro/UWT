"""Independent audit via direct coordinates, least squares in ambient R3, explicit MDS centring, CSV medians."""

from pathlib import Path
from collections import defaultdict
import argparse
import csv
import json
import hashlib
import statistics
from itertools import permutations
import libarchive
import openpyxl
import numpy as np

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("data", type=Path)
parser.add_argument("--report", type=Path, default=root / "report.json")
args = parser.parse_args()
if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
data = args.data
for entry in (root.parent / "uwb/SHA256SUMS").read_text().splitlines():
    digest, key = entry.split("  ", 1)
    assert hashlib.sha256((data / key).read_bytes()).hexdigest() == digest
book = openpyxl.load_workbook(
    data / "Anchor and tag nodes coordinates.xlsx", read_only=True, data_only=True
)
raw = list(book.active.values)
book.close()
points = {
    r[0]: np.array(r[1:4], dtype=np.float64)
    for r in raw
    if isinstance(r[0], str) and r[0].startswith(("WALL", "FLOOR"))
}
tag = points["FLOOR7"] + [0, 0, raw[14][2]]
ids = {"A2": "1d,1c,1b,7", "A4": "1d,1c,1b,1a", "B": "1c,3,5,6", "D": "1c,1b,2,6"}
ids.update(C1=ids["A2"], C2=ids["A4"])


def coord(layout):
    return np.array([points["WALL" + i] for i in layout.split(",")])


def auditfit(a, r):
    # Solve in ambient coordinates using the pinv of the centred landmarks.
    x = a[:3] - np.mean(a[:3], axis=0)
    d = r * r - np.sum(x * x, axis=1)
    y = np.linalg.lstsq(x, (np.mean(d) - d) / 2, rcond=1e-6)[0]
    h = np.sqrt(max(0, d.mean() - y @ y))
    mismatch = np.sqrt(np.mean((np.hypot(np.linalg.norm(x - y, axis=1), h) - r) ** 2))
    z = a[3] - np.mean(a[:3], axis=0)
    proj = np.linalg.lstsq(x, x @ z, rcond=1e-6)[0]
    height = np.linalg.norm(z - proj)
    diff = np.linalg.norm(proj - y)
    near, far = np.hypot(diff, height - h), np.hypot(diff, height + h)
    lengths = np.linalg.norm(a[:3] - a[3], axis=1)
    top = min(lengths + r)
    mid = (top + max(abs(lengths - r))) / 2

    def mds(fill):
        d = np.zeros((5, 5))
        d[:4, :4] = np.linalg.norm(a[:, None] - a[None], axis=2)
        d[4, :3] = d[:3, 4] = r
        d[4, 3] = d[3, 4] = fill
        m = np.eye(5) - np.ones((5, 5)) / 5
        vals, u = np.linalg.eigh(-m @ (d**2) @ m / 2)
        return np.sqrt(np.sum((u[4, 2:] - u[3, 2:]) ** 2 * vals[2:].clip(min=0)))

    return (
        mismatch,
        near,
        far,
        dict(
            projection=(near + far) / 2,
            mds_path=mds(top),
            mds_midpoint=mds(mid),
            triangle=mid,
        ),
    )


report = json.loads(args.report.read_text())
discrepancies = []


def compare(row, target, pred):
    assert abs(row["target_m"] - target) < 1e-12
    for key, value in pred.items():
        diff = abs(row["predicted_m"][key] - value)
        assert diff < 1e-6, (key, diff, value, row["predicted_m"][key])
        discrepancies.append(diff)
        assert abs(row["absolute_error_m"][key] - abs(value - target)) < 1e-6


assert len(report["survey"]["rows"]) == report["survey"]["masks"] == 16
assert {(row["layout"], row["mask"]) for row in report["survey"]["rows"]} == {
    (name, i) for name in set(ids.values()) for i in range(4)
}
captures = report["measurement"]["captures"]
expected = {
    key.split("  ")[1]
    for key in (root.parent / "uwb/SHA256SUMS").read_text().splitlines()
    if key.endswith(".rar") and key.split("_")[1][8:] in ids
}
assert len(captures) == len(expected) == 47
assert report["measurement"]["masks"] == 188
assert {capture["file"] for capture in captures} == expected
for row in report["survey"]["rows"]:
    i = row["mask"]
    a = coord(row["layout"])
    a = np.vstack([np.delete(a, i, axis=0), a[i]])
    rms, low, high, pred = auditfit(a, np.linalg.norm(a[:3] - tag, axis=1))
    assert (
        rms < 1e-8
        and abs(low - row["min_m"]) < 1e-6
        and abs(high - row["max_m"]) < 1e-6
    )
    compare(row, np.linalg.norm(tag - a[3]), pred)
for capture in report["measurement"]["captures"]:
    assert capture["file"].split("_")[1][8:] == capture["scenario"]
    assert sorted(r["mask"] for r in capture["rows"]) == list(range(4))
    groups = defaultdict(list)
    a = coord(ids[capture["scenario"]])
    with libarchive.file_reader(str(data / capture["file"])) as rar:
        content = b"".join(next(iter(rar)).get_blocks()).decode("ascii").splitlines()
    for r in csv.reader(content):
        if r:
            groups[r[5]].append(float(r[6]) / 100)
    assert (
        len(groups) == 4 and sum(len(x) for x in groups.values()) == capture["samples"]
    )
    medians = np.array([statistics.median(groups[k]) for k in sorted(groups)])
    for row in capture["rows"]:
        i = row["mask"]
        r = np.delete(medians, i)
        solutions = [auditfit(a[list(p)], r) for p in permutations(range(4))]
        best = min(s[0] for s in solutions)
        tied = [s[-1] for s in solutions if s[0] - best <= 1e-9]
        assert len(tied) == row["tied"]
        assert len(solutions) == row["assignments"]
        assert abs(row["visible_rms_m"] - best) < 1e-8
        assert sum(s[0] > 1e-8 for s in solutions) == row["infeasible_assignments"]
        pred = {k: statistics.median(d[k] for d in tied) for k in tied[0]}
        pred["no_map"] = statistics.median(r)
        compare(row, medians[i], pred)
for name in ["survey", "measurement"]:
    target = report[name]
    rows = (
        target["rows"]
        if name == "survey"
        else [dict(scenario=c["scenario"], **r) for c in captures for r in c["rows"]]
    )
    keys = target["macro_mae_m"]
    field = "layout" if name == "survey" else "scenario"
    assert set(target["per_group_mae_m"]) == {r[field] for r in rows}
    for key in keys:
        summary = []
        for label, group in target["per_group_mae_m"].items():
            value = statistics.mean(
                r["absolute_error_m"][key] for r in rows if r[field] == label
            )
            assert abs(value - group[key]) < 1e-12
            summary.append(value)
        assert abs(statistics.mean(summary) - keys[key]) < 1e-12
    controls = ["mds_path", "mds_midpoint"] + (
        ["no_map"] if name == "measurement" else []
    )
    threshold = min(keys[k] for k in controls) * 0.95
    assert target["improved"] is (threshold > 0 and keys["projection"] <= threshold)

print(
    "Verified",
    len(report["survey"]["rows"]),
    "survey masks,",
    len(report["measurement"]["captures"]) * 4,
    "radio masks, max discrepancy",
    max(discrepancies),
)
