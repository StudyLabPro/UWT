"""Exact identification and measurement checks for the CTTC link panel."""

from fractions import Fraction
from itertools import permutations

import numpy as np
import pytest

from uwt_modeling.link_experiment import _audit, _grid, survey
from uwt_modeling.link_removal import Band, EDGES, Fit, identify, two_radios
from uwt_modeling.reconstruction import distances


def test_two_feasible_distances_need_not_contain_the_midpoint():
    points = [(0, 0, 0), (4, 0, 0), (0, 3, 0), (1, 1, 5), (1, 1, 2)]
    edges = {(i, j): sum((x-y)**2 for x, y in zip(points[i], points[j]))
             for i, j in EDGES if (i, j) != (3, 4)}
    result = identify(edges, (3, 4))
    assert not result.unique
    assert result.bounds() == (3, 7)
    assert result.contains(9) and result.contains(49) and not result.contains(25)
    del edges[1, 2]
    relaxed = identify(edges, (3, 4))
    assert relaxed.kind == "disjoint" and relaxed.contains(25)
    assert relaxed.bounds()[0] <= 3 and relaxed.bounds()[1] >= 7


def test_collinear_common_points_and_adjacent_loss():
    points = [(0, 0, 0), (4, 0, 0), (1, 0, 0), (1, 0, 5), (1, 2, 0)]
    for removed in [None, (2, 4), (2, 3), (1, 2)]:
        row = survey(points, (3, 4), removed)
        assert (row["min_m"], row["max_m"]) == (3, 7)
    points[4] = (2, 0, 0)
    assert survey(points, (3, 4), (2, 4))["unique"]


def test_two_bands_can_touch_or_be_disjoint():
    first = Band(Fraction(2), Fraction(1))
    touching = Band(Fraction(5), Fraction(4))
    fit = Fit("disjoint", (first, touching))
    assert fit.unique and fit.contains(3)
    assert fit.bounds() == pytest.approx((3**.5, 3**.5))
    delta = Fraction(1, 10**30)
    assert not Fit("disjoint", (first, Band(5 - delta, Fraction(4)))).unique
    with pytest.raises(ValueError):
        Fit("disjoint", (first, Band(5 + delta, Fraction(4))))


def test_one_hidden_relation_becomes_ambiguous_after_loss():
    points = [(0, 0, 0), (4, 0, 0), (0, 3, 0), (1, 1, 0), (1, 1, 2)]
    assert survey(points, (3, 4), None)["unique"]
    after = survey(points, (3, 4), (2, 4))
    assert after["min_m"] < after["max_m"]
    assert not after["unique"]


def test_audit_rejects_invalid_distances_and_solver_rejects_extra_data():
    full = {e: 1 for e in EDGES}
    with pytest.raises(ValueError):
        identify(full, (3, 4))
    with pytest.raises(ValueError):
        identify({}, (3, 4))
    with pytest.raises(ValueError):
        _grid(1.00001)
    del full[3, 4]
    with pytest.raises(ArithmeticError):
        _audit(full, (3, 4), 1)  # a regular four-simplex needs dimension four


def test_all_deletions_reconstruct_under_relabelling():
    rng = np.random.default_rng(101)
    for _ in range(5):
        points = rng.integers(-4, 5, (5, 3)).astype(float)
        for target in EDGES:
            orig = survey(points, target, None)
            for loss in EDGES:
                if loss == target:
                    continue
                row = survey(points, target, loss)
                assert row["min_m"] <= orig["min_m"] + 1e-12
                assert row["max_m"] >= orig["max_m"] - 1e-12


@pytest.mark.parametrize("pair", [(2., 7.), (.1, .3), (50., .1)])
def test_radio_invariant_to_assignment_order_and_never_reads_hidden(pair):
    anchors = np.array([[0., 0., 0.], [3., 0., 0.], [2., 1., 0.], [0., 2., 1.]])
    fit = two_radios(distances(anchors), pair)
    assert fit["no_map_m"] == sum(pair) / 2
    assert 2 <= fit["tied"] <= 24
    for order in permutations(range(4)):
        assert two_radios(distances(anchors[list(order)]), pair[::-1]) == pytest.approx(fit)
    for bad in [pair[:1], [0., .1], [np.nan, .1]]:
        with pytest.raises(ValueError):
            two_radios(distances(anchors), bad)
