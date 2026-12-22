import numpy as np
import pytest

from uwt_modeling.encounter import choose_anchor, compatible, encounter, mirror_positions
from uwt_modeling.encounter_experiment import check_event, rational, score_options, shifted


def crossing(z):
    return np.array([[[-2., 0., 0.], [2., 0., 0.]], [[0., -2., z], [0., 2., z]]])


def test_apparent_contact_has_positive_surface_gap_in_space():
    pair = crossing(2)
    hit = encounter(pair, [.25, .5], [0, 8])
    assert hit["space"]["midpoint_m"] == [0, 0, 1]
    assert hit["space"]["time_s"] == 4
    assert hit["screen"]["clearance_m"] == -.75
    assert hit["space"]["clearance_m"] == 1.25
    assert hit["apparent_only"]
    changed = encounter(crossing(0), [.25, .5], [0, 8])
    assert changed["space"]["contact"] and not changed["apparent_only"]
    assert encounter(pair, [.8, 1.2], [0, 8])["space"]["contact"]


def test_minimum_may_occur_at_different_projection_times():
    paths = np.array([[[0, 0, 0], [0, 0, 0]], [[-1, 0, 0], [1, 0, 2]]])
    hit = encounter(paths, [0, 0], [3, 7])
    assert hit["space"]["time_s"] == 4
    assert hit["screen"]["time_s"] == 5
    assert hit["apparent_only"]


def test_endpoint_and_nonunique_minima():
    paths = np.array([[[0, 0, 0], [1, 1, 1]], [[1, 0, 0], [2, 1, 1]]])
    e = encounter(paths, [0, 1], [3, 7])["space"]
    assert e["all_times"] and e["time_s"] == 3 and e["clearance_m"] == 0
    paths[1, 1, 0] += 1
    assert encounter(paths, [0, 1], [3, 7])["space"]["time_s"] == 3
    assert encounter(paths[:, ::-1], [0, 1], [3, 7])["space"]["time_s"] == 7


def test_moving_coordinate_frame_and_rational_control():
    paths = np.array([[[1, 0, 4], [1, 4, -2]], [[2, 3, -2], [4, 1, 5]]])
    result = shifted(paths, [1., .5])
    for dim, key in [(2, "screen"), (3, "space")]:
        check_event(rational(paths[:, :, :dim], [1., .5]), result[key])


def test_invalid_paths():
    with pytest.raises(ValueError):
        encounter(crossing(2), [-1, 0], [2, 3])
    with pytest.raises(ValueError):
        encounter(crossing(np.nan), [1, 0], [2, 3])
    with pytest.raises(ValueError):
        encounter(crossing(0), [0, 1], [7, 7])
    with pytest.raises(ValueError):
        encounter(crossing(0)[:1], [0, 1], [0, 1])


def test_query_distinguishes_the_stage_two_mirror_maps():
    anchors = np.array([[0, 0, 0], [4, 0, 0], [0, 3, 0]])
    tag = np.array([1, 1, 2])
    positions = mirror_positions(anchors, np.linalg.norm(anchors - tag, axis=1))
    np.testing.assert_allclose(positions, [[1, 1, -2], [1, 1, 2]], atol=1e-12)
    options = np.array([[2, 1, 0], [2, 1, 1]])
    assert choose_anchor(anchors, options) == 1
    outcomes, baseline = score_options(positions, tag, [1, 1, 5], options, .02)
    np.testing.assert_allclose(outcomes, [[2., 1.], [0., 0.]], atol=1e-12)
    np.testing.assert_allclose(baseline, [2., 1.])
    np.testing.assert_allclose(outcomes.mean(axis=0), [1., .5])


def test_query_keeps_endpoint_readings_and_rejects_empty_sets():
    positions = np.array([[1, 0, 0], [2, 0, 0]])
    mask = compatible(positions, [0, 0, 0], [.9, 1.1, 2.1], .1)
    np.testing.assert_array_equal(mask, [[1, 0], [1, 0], [0, 1]])
    with pytest.raises(ValueError, match="both"):
        compatible(positions, [0, 0, 0], [.1], .01)
    with pytest.raises(ValueError, match="collinear"):
        mirror_positions(np.zeros((3, 3)), [1, 2, 3])
    with pytest.raises(ValueError, match="no real"):
        mirror_positions(np.eye(3), [0, 0, 0])
