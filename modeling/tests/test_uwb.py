"""Integrity and leakage checks for the CTTC measurement pilot."""

from hashlib import sha256

import numpy as np
import pytest

from uwt_modeling import uwb


def test_manifest_and_split():
    manifest = uwb.MANIFEST.read_bytes()
    assert sha256(manifest).hexdigest() == uwb.MANIFEST_HASH
    names = [line.split(b"  ", 1)[1] for line in manifest.splitlines()]
    assert len(set(names)) == 64
    assert sum(n.endswith(b".rar") for n in names) == 62
    dev, held = map(set, uwb.SPLITS.values())
    assert dev | held == set(uwb.WALLS) and dev.isdisjoint(held)
    assert not {frozenset(uwb.WALLS[s]) for s in dev}.intersection(
        frozenset(uwb.WALLS[s]) for s in held
    )


def test_position_and_quality_are_ignored():
    first = ["date,time,1,1,1,id,123.0,100,200,300,99"]
    other = ["date,time,1,0,1,id,123.0,NA,NA,NA,0"]
    for rows in (first, other):
        samples, rejected = uwb.groups(rows)
        np.testing.assert_array_equal(samples[0], [1.23])
        assert rejected == 0


def test_invalid_ranges_counted():
    rows = [f"d,t,1,0,1,id,{x},0,0,0,0" for x in (0, -1, "NaN", "inf", 2)]
    samples, rejected = uwb.groups(rows)
    np.testing.assert_array_equal(samples[0], [.02])
    assert rejected == 4
    with pytest.raises(ValueError):
        uwb.groups(["bad row"])


def test_multiset_scoring_scores_each_shuffle_and_rejects_missing_radios():
    # Averaging predictions before matching would incorrectly give zero.
    assert uwb.losses([1, 3], {"case": [[0, 2], [2, 4]]}) == {"case": 1}
    assert uwb.losses([1, 3], {"case": [[3, 1]]}) == {"case": 0}
    with pytest.raises(ValueError):
        uwb.losses([1, 3], {"case": [[1]]})


def test_static_estimate_and_repeatable_shuffle():
    sample = [np.arange(1, 12), np.arange(41, 52)]
    prediction = uwb.estimate(sample, 9)
    assert prediction["q10"] == [[2, 42]]
    assert prediction["median"] == [[6, 46]]
    assert len(prediction["shuffled"]) == 20
    assert prediction == uwb.estimate(sample, 9)


def test_macro_does_not_overweight_large_scenarios():
    def row(s, value):
        return {"scenario": s, "used": 4, "rejected": 0,
                "mae_m": {"q10": value, "mean": 1, "median": 1, "shuffled": 2}}
    rows = [row(s, 0.) for s in uwb.WALLS if s != "B"] + [row("B", 3.)] * 55
    assert uwb.aggregate(rows)["macro_mae_m"]["held_out"]["q10"] == .5
    assert uwb.aggregate(rows)["passed"]
    rows[-1]["mae_m"] = None
    assert not uwb.aggregate(rows)["passed"]


def test_corrupt_input_never_reaches_estimator(tmp_path):
    (tmp_path / "Anchor and tag nodes coordinates.xlsx").write_bytes(b"invalid")
    with pytest.raises(ValueError, match="checksum"):
        uwb.inputs(tmp_path, False)
