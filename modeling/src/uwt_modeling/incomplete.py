"""Recover one hidden tag range. See papers/notes/incomplete/protocol.md."""

from __future__ import annotations

import argparse
from itertools import permutations
import json
from pathlib import Path

import numpy as np

from . import uwb
from .reconstruction import classical_mds, distances, range_extremes

MODELS = ("projection", "mds_path", "mds_midpoint", "triangle")
SCENARIOS = uwb.SPLITS["held_out"]


def _labelled(anchors, visible):
    """Last anchor is the one without an observed tag range."""
    fit = range_extremes(anchors, visible)
    upper = np.min(visible + anchors[3, :3])
    lower = np.max(np.abs(visible - anchors[3, :3]))
    midpoint = (lower + upper) / 2
    graph = np.zeros((5, 5))
    graph[:4, :4] = anchors
    graph[4, :3] = graph[:3, 4] = visible

    def mds(fill):
        graph[4, 3] = graph[3, 4] = fill
        return float(classical_mds(graph, 3)[3, 4])

    return {**fit, "predicted_m": {
        "projection": (fit["min_m"] + fit["max_m"]) / 2,
        "mds_path": mds(upper), "mds_midpoint": mds(midpoint),
        "triangle": float(midpoint),
    }}


def anonymous(anchors, visible):
    """Both MDS controls use exactly the same visible-only alignment."""
    alternatives = [_labelled(anchors[np.ix_(order, order)], visible)
                    for order in permutations(range(4))]
    best = min(a["visible_rms_m"] for a in alternatives)
    tied = [a for a in alternatives if a["visible_rms_m"] <= best + 1e-9]
    predictions = {name: float(np.median([a["predicted_m"][name] for a in tied]))
                   for name in MODELS}
    predictions["no_map"] = float(np.median(visible))
    return {"assignments": len(alternatives), "tied": len(tied), "visible_rms_m": best,
            "infeasible_assignments": sum(a["visible_rms_m"] > 1e-8 for a in alternatives),
            "predicted_m": predictions}


def _score(fit, target):
    if not np.isfinite(target) or target <= 0:
        raise ValueError("invalid held-out range")
    return {**fit, "target_m": float(target),
            "absolute_error_m": {k: float(abs(v - target)) for k, v in fit["predicted_m"].items()}}


def geometry(anchors, truth):
    rows = []
    for i in range(4):
        order = [j for j in range(4) if j != i] + [i]
        fit = _labelled(anchors[np.ix_(order, order)], truth[order[:3]])
        if not fit["min_m"] - 1e-7 <= truth[i] <= fit["max_m"] + 1e-7:
            raise ArithmeticError("geometric target outside recovered extrema")
        rows.append({"mask": i, **_score(fit, truth[i])})
    return rows


def recording(anchors, samples):
    if len(samples) != 4 or any(len(group) == 0 for group in samples):
        raise ValueError("four usable radio streams required")
    rows = []
    for i in range(4):
        visible = np.array([np.median(x) for j, x in enumerate(samples) if j != i])
        fit = anonymous(anchors, visible)
        rows.append({"mask": i, **_score(fit, np.median(samples[i]))})
    return rows


def _mean(errors):
    return {name: float(np.mean([e[name] for e in errors])) for name in errors[0]}


def _summary(groups, controls):
    per_group = {k: _mean(v) for k, v in groups.items()}
    avg = _mean(list(per_group.values()))
    improved = all(avg["projection"] < avg[k] and avg["projection"] <= .95 * avg[k]
                   for k in controls)
    return {"per_group_mae_m": per_group, "macro_mae_m": avg, "improved": improved}


def ambiguity():
    anchor = np.array([[0., 0., 0.], [4., 0., 0.], [0., 3., 0.], [1., 1., 5.]])
    tags = [[1., 1., z] for z in [2., -2.]]
    ranges = [distances(np.vstack((anchor, p)))[-1, :4] for p in tags]
    if not np.array_equal(ranges[0][:3], ranges[1][:3]):
        raise ArithmeticError("example must have identical observed ranges")
    extra = [2., 1., 1.]
    return {"anchors": anchor.tolist(), "extra_anchor": extra,
            "maps": [{"tag": p, "ranges_m": r.tolist(),
                      "extra_range_m": float(np.linalg.norm(np.subtract(p, extra)))}
                     for p, r in zip(tags, ranges)],
            "fit": _labelled(distances(anchor), ranges[0][:3])}


def run(paths):
    walls, tag = uwb.survey(next(p for p in paths if p.suffix == ".xlsx"))
    matrices, labelled, radio = {}, [], []
    layouts, capture_scores = {}, {s: [] for s in SCENARIOS}
    for scenario in SCENARIOS:
        ids = uwb.WALLS[scenario]
        coordinates = np.stack([walls["WALL" + i] for i in ids])
        matrices[scenario] = distances(coordinates)
        layout = ",".join(ids)
        if layout not in layouts:
            truth = np.linalg.norm(coordinates - tag, axis=1)
            rows = geometry(matrices[scenario], truth)
            labelled.extend({"layout": layout, **row} for row in rows)
            layouts[layout] = [row["absolute_error_m"] for row in rows]

    for path in paths:
        if path.suffix != ".rar":
            continue
        scenario = path.name.split("_")[1].removeprefix("Scenario")
        if scenario in SCENARIOS:
            samples, rejected = uwb.groups(uwb.csv_rows(path))
            rows = recording(matrices[scenario], samples)
            capture_scores[scenario].append(_mean([r["absolute_error_m"] for r in rows]))
            radio.append({"file": path.name, "scenario": scenario, "rejected": rejected,
                          "samples": sum(map(len, samples)), "rows": rows})
    if len(labelled) != 16 or len(radio) != 47 or not all(capture_scores.values()):
        raise ValueError("incomplete panel")
    all_masks = [r for capture in radio for r in capture["rows"]]
    mds = ("mds_path", "mds_midpoint")
    return {
        "record": "10.5281/zenodo.5996710", "input_manifest_sha256": uwb.MANIFEST_HASH,
        "ambiguity": ambiguity(),
        "survey": {"rows": labelled, "masks": len(labelled),
                   "distinct_extremes": sum(r["max_m"] - r["min_m"] > 1e-7 for r in labelled),
                   **_summary(layouts, mds)},
        "measurement": {"captures": radio, "masks": len(all_masks),
                        "tied_masks": sum(r["tied"] > 1 for r in all_masks),
                        "infeasible_masks": sum(r["visible_rms_m"] > 1e-8 for r in all_masks),
                        "infeasible_assignments": sum(r["infeasible_assignments"] for r in all_masks),
                        **_summary(capture_scores, (*mds, "no_map"))},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    report = run(uwb.inputs(args.directory, args.download))
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, sort_keys=True, allow_nan=False)
        output.write("\n")
    for key in ["survey", "measurement"]:
        print(key, report[key]["masks"], report[key]["macro_mae_m"], report[key]["improved"])
