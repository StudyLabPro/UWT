"""Labelled and anonymous one-link completion, without the field dataset."""

import numpy as np
import pytest

from uwt_modeling.incomplete import (
    _summary, ambiguity, anonymous, geometry, recording,
)
from uwt_modeling.reconstruction import distances, range_extremes


def test_reflections_are_observationally_identical():
    example = ambiguity()
    a, b = example["maps"]
    assert a["ranges_m"][:3] == b["ranges_m"][:3]
    assert (a["ranges_m"][-1], b["ranges_m"][-1]) == (3, 7)
    assert a["extra_range_m"] != b["extra_range_m"]
    assert example["fit"]["min_m"] == pytest.approx(3)
    assert example["fit"]["max_m"] == pytest.approx(7)
    assert example["fit"]["predicted_m"]["projection"] == pytest.approx(5)


def test_exact_extrema_match_direct_reflection_of_random_clouds():
    rng = np.random.default_rng(101)
    for _ in range(100):
        a, b, c, other, tag = rng.normal(size=(5, 3))
        normal = np.cross(b - a, c - a)
        normal /= np.linalg.norm(normal)
        reflection = tag - 2 * normal * (normal @ (tag - a))
        low, high = sorted(np.linalg.norm(t - other) for t in (tag, reflection))
        d = distances(np.array([a, b, c, other, tag]))
        fit = range_extremes(d[:4, :4], d[4, :3])
        assert fit["rank"] == 2
        assert fit["visible_rms_m"] < 1e-9
        assert fit["min_m"] == pytest.approx(low, abs=1e-9)
        assert fit["max_m"] == pytest.approx(high, abs=1e-9)


def test_collinear_and_coincident_landmarks():
    for rank, xs in [(1, [-1, 0, 1]), (0, [0, 0, 0])]:
        d = distances([[x, 0, 0] for x in xs] + [[0, 3, 0], [0, 0, 4]])
        fit = range_extremes(d[:4, :4], d[4, :3])
        assert fit["rank"] == rank
        assert fit["min_m"] == pytest.approx(1)
        assert fit["max_m"] == pytest.approx(7)


def test_invalid_and_inconsistent_ranges():
    d = distances([[0], [1], [2], [3]])
    for visible in [[1, 2], [1, 2, np.nan], [1, -1, 2]]:
        with pytest.raises(ValueError):
            range_extremes(d, visible)
    assert range_extremes(d, [1, 1, 20])["visible_rms_m"] > 1e-8
    for i in [2, 3]:
        invalid = d.copy()
        invalid[0, i] = invalid[i, 0] = 50
        with pytest.raises(ValueError, match="inconsistent"):
            range_extremes(invalid, [1, 2, 3])
    with pytest.raises(ValueError):
        recording(d, [[1], [2], [3]])


def test_mds_controls_use_only_observations_and_fixed_3d_rank():
    example = ambiguity()
    fit = example["fit"]
    anchors = np.asarray(example["anchors"])
    visible = np.array(example["maps"][0]["ranges_m"][:3])
    other = np.linalg.norm(anchors[:3] - anchors[3], axis=1)
    path = np.min(visible + other)
    middle = (path + np.max(abs(visible - other))) / 2
    for name, fill in [("mds_path", path), ("mds_midpoint", middle)]:
        d = distances(np.vstack((anchors, [1., 1., 2.])))
        d[4, 3] = d[3, 4] = fill
        h = np.eye(5) - np.ones((5, 5)) / 5
        values, vec = np.linalg.eigh(-h @ (d**2) @ h / 2)
        expected = np.sqrt(np.sum((vec[3, -3:] - vec[4, -3:])**2 * values[-3:].clip(min=0)))
        assert fit["predicted_m"][name] == pytest.approx(expected)


def test_hidden_measurement_cannot_change_alignment_or_predictions():
    d = distances(ambiguity()["anchors"])
    first = recording(d, [[2], [3], [4], [5]])[-1]
    other = recording(d, [[2], [3], [4], [1400, 1000, 1300]])[-1]
    assert first["assignments"] == 24
    assert other["target_m"] == 1300
    assert first["target_m"] != other["target_m"]
    for key in ["predicted_m", "tied", "infeasible_assignments", "visible_rms_m"]:
        assert first[key] == other[key]
    assert first["predicted_m"]["no_map"] == 3


def test_labelled_and_unlabelled_order_invariance():
    d = distances([[0, 0, 0], [2, 0, 0], [0, 4, 0], [2, 3, 4], [4, 3, 1]])
    anchors = d[:4, :4]
    assert len(geometry(anchors, d[4, :4])) == 4
    a = anonymous(anchors, d[4, :3])
    order = [1, 3, 2, 0]
    b = anonymous(anchors[np.ix_(order, order)], d[4, [2, 0, 1]])
    assert a["tied"] == b["tied"]
    assert a["predicted_m"] == pytest.approx(b["predicted_m"])


def test_macro_weights_recordings_then_scenarios_and_requires_both_controls():
    def scores(loss):
        return {"projection": loss, "mds_path": 1., "mds_midpoint": .99}
    groups = {"A": [scores(.9)] * 5, "B": [scores(1)]}
    controls = ["mds_path", "mds_midpoint"]
    assert _summary(groups, controls)["macro_mae_m"]["projection"] == pytest.approx(.95)
    assert _summary(groups, controls[:1])["improved"]
    assert not _summary(groups, controls)["improved"]
