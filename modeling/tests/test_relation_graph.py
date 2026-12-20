import json
from fractions import Fraction
from itertools import combinations
from math import inf, nan, nextafter
from sys import float_info

import numpy as np
import pytest

from uwt_modeling import relation_graph
from uwt_modeling.metrics import check_metric_axioms
from uwt_modeling.structures import RelationSpace


@pytest.mark.parametrize("radius,count", [(0, 0), (0.99, 0), (1, 3), (2, 5), (3, 6)])
def test_four_part_graph(radius, count):
    graph = relation_graph([0, 1, 2, 3], radius)
    assert json.loads(json.dumps(graph, allow_nan=False)) == graph
    assert set(graph) == {"distances", "edges"}
    assert graph["distances"] == [
        [0, 1, 2, 3],
        [1, 0, 1, 2],
        [2, 1, 0, 1],
        [3, 2, 1, 0],
    ]
    assert check_metric_axioms(np.array(graph["distances"]))["is_metric"]
    assert len(graph["edges"]) == count
    assert graph["edges"] == [[i, j] for i, j in combinations(range(4), 2) if j - i <= radius]


def test_unsorted_parts_are_invariant_under_exact_translation():
    offsets = [2.5, 1.5, -0.25, 1.75]
    graph = relation_graph(offsets, 0.75)
    assert graph["edges"] == [[0, 3], [1, 3]]
    assert relation_graph([x + 2**48 for x in offsets], 0.75) == graph


def test_zero_radius_connects_coincident_parts_only():
    assert relation_graph([1, -1, 1, 0], 0)["edges"] == [[0, 2]]


def test_balansis_residual_breaks_rounded_ties_in_both_directions():
    # 1 + 2**-54 rounds to 1. Comparing only the displayed distance is wrong.
    offsets = [-2.0**-54, 1.0, -1.0, 2.0**-54]
    graph = relation_graph(offsets, 1.0)
    assert graph["distances"][0][1] == graph["distances"][0][2] == 1.0
    assert graph["edges"] == [
        [i, j] for i, j in combinations(range(4), 2)
        if abs(Fraction(offsets[j]) - Fraction(offsets[i])) <= 1
    ]


def test_norm_preserves_large_and_subnormal_values():
    tiny = nextafter(0, 1)
    graph = relation_graph([0, tiny, 1, float_info.max], 0)
    assert graph["distances"][0] == [0, tiny, 1, float_info.max]
    assert graph["edges"] == []
    json.dumps(graph, allow_nan=False)


def test_additive_relations_do_not_wrap_and_periodic_relations_still_do():
    a, b = np.array([2]), np.array([3])
    line = RelationSpace(modulus=None, dim=1)
    ring = RelationSpace(modulus=6, dim=1)
    assert line.metric_projection(line.compose(a, b)) == 5
    assert ring.metric_projection(ring.compose(a, b)) == 1


@pytest.mark.parametrize("radius", [-1, nan, inf, -inf])
def test_radius_must_be_finite_and_nonnegative(radius):
    with pytest.raises(ValueError):
        relation_graph([0, 1, 2, 3], radius)


@pytest.mark.parametrize("offsets", [[], [0, 1, 2], [0, 1, 2, 3, 4], [0, 1, 2, nan], [0, 1, 2, inf]])
def test_four_finite_offsets_required(offsets):
    with pytest.raises(ValueError):
        relation_graph(offsets, 1)


def test_invalid_numbers_and_unrepresentable_distances_are_rejected():
    with pytest.raises(TypeError):
        relation_graph([0, True, 2, 3], 1)
    with pytest.raises(TypeError):
        relation_graph([0, 1, 2, 3], "1")
    with pytest.raises(OverflowError):
        relation_graph([0, 1, -float_info.max, float_info.max], 2)
