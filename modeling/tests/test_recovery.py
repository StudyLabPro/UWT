import numpy as np
import pytest

from uwt_modeling.reconstruction import (
    classical_mds, distances, hops, midranks, score, signed_root,
)
from uwt_modeling.recovery_experiment import _controls, replay, summarize, trial


def test_distances_full_information():
    p = np.array([[2., -1.], [5., -1.], [2., 3.]])
    d = np.array([[0., 3., 4.], [3., 0., 5.], [4., 5., 0.]])
    np.testing.assert_array_equal(distances(p), d)
    np.testing.assert_array_equal(signed_root(p[1:] - p[0]), d)
    np.testing.assert_allclose(classical_mds(d, 2), d, atol=1e-13)
    assert score(d, d * 4, fit_scale=True) == {"loss": 0., "scale": .25}
    assert score(d, d * 4, fit_scale=False)["loss"] == pytest.approx(3)


def test_equal_ranks_and_nonidentifiable_shape():
    a = distances([[0], [1], [3]])
    b = distances([[0], [1], [4]])
    np.testing.assert_array_equal(midranks(a), midranks(b))
    assert score(a, b, fit_scale=True)["loss"] > 0
    ties = midranks(distances([[0], [1], [2]]))
    assert ties[0, 1] == ties[1, 2] == .5


def test_binary_hops_and_disconnection():
    adj = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
    assert hops(adj)[0, 2] == 2
    assert hops(np.zeros_like(adj)) is None
    with pytest.raises(ValueError):
        hops(adj * 2)


@pytest.mark.parametrize("bad", [[[0, 1], [2, 0]], [[0, np.nan], [np.nan, 0]], [[0, -1], [-1, 0]]])
def test_invalid_measurements(bad):
    with pytest.raises(ValueError):
        classical_mds(bad, 1)


def test_controls_and_summary():
    d = distances(np.arange(8).reshape(-1, 1))
    _, m, graphs = _controls(d, 35, (2, 1, 8))
    for graph in graphs:
        assert graph.sum() == 2 * m
        np.testing.assert_array_equal(graph, graph.T)
        assert not graph.diagonal().any()
    row = trial(0, 2, 32)
    report = summarize([row])
    assert report["numerical_pass"]
    assert report["groups"][0]["levels"]["100"]["random"]["paired_gain"] == 0
    assert row["graphs"]["10"]["proximity"]["loss"] == 1


def test_clock_pair_certificate_at_large_integer_offsets():
    # Midpoints 1 and 7, receivers 3 and 5. The two radii total 4.
    records = [[2**60 + x for x in r] for r in [[0, 3, 3], [5, 5, 9]]]
    summary = replay([records], blocks=1, events=2)
    assert summary["violations"] == 0
    assert summary["max_error_ns"] == 4


@pytest.mark.parametrize("bad", [[[0, 3, 2], [4, 5, 6]], [[0, 0, 2], [1, 1, 3]], [[0, True, 2], [3, 4, 5]]])
def test_malformed_clock_records_fail(bad):
    with pytest.raises(ValueError):
        replay([bad], blocks=1, events=2)
