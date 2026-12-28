"""Replay the CTTC panel and remove each admissible second edge."""

from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean

import numpy as np

from . import incomplete, uwb
from .link_removal import EDGES, POINTS, identify, two_radios
from .reconstruction import distances

REFERENCE = "657c7d93f56c1aa8fbb45b6266b724d82c3b4912fadd32508c39b5f945aa6c3e"


def _grid(cell):
    number = round(float(cell) * 10000)
    if abs(number / 10000 - cell) > 1e-12:
        raise ValueError("off the survey grid")
    return Fraction(number, 10000)


def _audit(observed, target, length):
    """Check Euclidean dimension via centred Gram eigenvalues after target filling."""
    filled = observed.copy()
    filled[target] = length**2
    absent = set(EDGES) - set(filled)
    omit = next(iter(absent)) if absent else (None,)
    # The two cliques overlap on a common triangle. Its copies are congruent,
    # so rigid motions can glue the cliques with no requirement on the absent edge.
    for deleted in omit:
        ids = [i for i in POINTS if i != deleted]
        d2 = np.zeros((len(ids), len(ids)))
        for i, a in enumerate(ids):
            for j, b in enumerate(ids[:i]):
                d2[i, j] = d2[j, i] = float(filled[b, a])
        center = np.eye(len(ids)) - 1 / len(ids)
        eigen = np.linalg.eigvalsh(-0.5 * center @ d2 @ center)
        if eigen.min() < -1e-10 or (eigen > 1e-10).sum() > 3:
            raise ArithmeticError("endpoint has no three-dimensional embedding")


def survey(points, target, removed):
    retained = {
        edge: sum((_grid(x) - _grid(y))**2 for x, y in zip(points[edge[0]], points[edge[1]]))
        for edge in EDGES if edge != target and edge != removed
    }
    # Neither hidden edge reaches the solver.
    result = identify(retained, target)
    lo, hi = result.bounds()
    _audit(retained, target, lo)
    _audit(retained, target, hi)
    truth = sum((_grid(x) - _grid(y))**2 for x, y in zip(points[target[0]], points[target[1]]))
    if not result.contains(truth) or (lo == hi) != result.unique:
        raise ArithmeticError("target or identification mismatch")
    return {
        "removed": removed, "kind": result.kind, "unique": result.unique,
        "min_m": lo, "max_m": hi, "width_m": hi - lo,
        "target_m": float(truth)**0.5, "midpoint_m": (lo + hi) / 2,
        "absolute_error_m": abs((lo + hi) / 2 - float(truth)**0.5),
    }


def labelled(walls, tag, reference):
    setups = {tuple(uwb.WALLS[s]) for s in incomplete.SCENARIOS}
    rows = []
    for layout in sorted(setups):
        xyz = [walls["WALL" + a] for a in layout] + [tag]
        for i in range(4):
            target = i, 4
            key = {"layout": ",".join(layout), "hidden": target}
            base = survey(xyz, target, None)
            previous = next(
                r for r in reference if r["layout"] == key["layout"] and r["mask"] == i
            )
            if abs(base["midpoint_m"] - previous["predicted_m"]["projection"]) > 1e-6:
                raise ArithmeticError("disagreement with stage two")
            rows.append({**key, **base})
            for edge in EDGES:
                if edge == target:
                    continue
                row = survey(xyz, target, edge)
                if row["min_m"] > base["min_m"] + 1e-12 or row["max_m"] < base["max_m"] - 1e-12:
                    raise ArithmeticError("loss narrowed the feasible set")
                rows.append({**key, **row, "lost_uniqueness": base["unique"] and not row["unique"]})
    return rows


def geometry_summary(rows):
    return {"count": len(rows), "unique": sum(r["unique"] for r in rows),
            "lost_uniqueness": sum(r.get("lost_uniqueness", False) for r in rows),
            "mean_width_m": fmean(r["width_m"] for r in rows),
            "max_width_m": max(r["width_m"] for r in rows),
            "mae_m": fmean(r["absolute_error_m"] for r in rows)}


def measurement(walls, reference):
    rows = []
    for recording in reference:
        scenario = recording["scenario"]
        matrix = distances(np.stack([walls["WALL" + a] for a in uwb.WALLS[scenario]]))
        # Stage two replay produces each stream's median once as its target.
        ranges = [r["target_m"] for r in recording["rows"]]
        for i, target in enumerate(ranges):
            for j in range(4):
                if i == j:
                    continue
                pair = [x for k, x in enumerate(ranges) if k not in (i, j)]
                fit = two_radios(matrix, pair)
                rows.append({"file": recording["file"], "scenario": scenario,
                             "hidden": i, "removed": j, **fit,
                             "mapped_error_m": abs(fit["mapped_m"] - target),
                             "no_map_error_m": abs(fit["no_map_m"] - target)})
    return rows


def macro(rows):
    scores = {}
    for scenario in incomplete.SCENARIOS:
        group = [r for r in rows if r["scenario"] == scenario]
        # Every capture has 4 x 3 cases, so the two inner means can be pooled.
        if not group or any(sum(r["file"] == f for r in group) != 12
                            for f in {r["file"] for r in group}):
            raise ValueError("unbalanced panel")
        scores[scenario] = {name: fmean(r[name + "_error_m"] for r in group)
                            for name in ("mapped", "no_map")}
    avg = {name: fmean(group[name] for group in scores.values()) for name in ("mapped", "no_map")}
    return {"per_scenario_mae_m": scores, "macro_mae_m": avg, "count": len(rows),
            "tied": sum(r["tied"] > 1 for r in rows), "passed": avg["mapped"] <= .95 * avg["no_map"]}


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def run(paths):
    prior = incomplete.run(paths)
    if sha256(encode(prior)).hexdigest() != REFERENCE:
        raise ArithmeticError("stage two replay differs")
    walls, tag = uwb.survey(next(p for p in paths if p.suffix == ".xlsx"))
    rows = labelled(walls, tag, prior["survey"]["rows"])
    radios = measurement(walls, prior["measurement"]["captures"])
    if len(rows) != 160 or len(radios) != 564:
        raise ArithmeticError("incomplete removal panel")
    groups = {"original": [r for r in rows if r["removed"] is None],
              "removed": [r for r in rows if r["removed"] is not None]}
    for kind in ("incident", "disjoint"):
        groups[kind] = [r for r in rows if r["kind"] == kind]
    return {
        "record": prior["record"], "stage_two_sha256": REFERENCE,
        "input_manifest_sha256": uwb.MANIFEST_HASH,
        "survey": {name: geometry_summary(group) for name, group in groups.items()},
        "radio": macro(radios), "survey_cases": rows, "radio_cases": radios,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = run(uwb.inputs(args.directory, False))
    with args.out.open("xb") as stream:
        stream.write(encode(result))
    print(result["survey"], result["radio"])
