import json
from itertools import permutations

import pytest

from uwt_modeling import relation_graph, relation_horizon


@pytest.mark.parametrize("radius,expected", [
    (0, [0, None, None, None]),
    (1, [0, 1, 2, 3]),
    (2, [0, 1, 1, 2]),
    (3, [0, 1, 1, 1]),
])
def test_causal_arrival_and_convergence(radius, expected):
    h = relation_horizon([0, 1, 2, 3], radius)
    assert h["graph"] == relation_graph([0, 1, 2, 3], radius)
    assert h["arrivals"][0] == expected
    assert h["arrivals"][-1] == expected[::-1]
    assert h["convergence"] == max(t for t in expected if t is not None)
    assert h["components"] == ([[0, 1, 2, 3]] if radius else [[0], [1], [2], [3]])
    assert json.loads(json.dumps(h, allow_nan=False)) == h


def test_components_are_invariant_under_relabelling():
    for offsets in permutations([0, 1, 4, 5]):
        h = relation_horizon(list(offsets), 1)
        assert h["convergence"] == 1
        assert {tuple(sorted(offsets[i] for i in group)) for group in h["components"]} == {
            (0, 1), (4, 5)
        }
        for i, row in enumerate(h["arrivals"]):
            for j, t in enumerate(row):
                assert t == (abs(offsets[i] - offsets[j]) if offsets[i] // 4 == offsets[j] // 4 else None)


def test_rounded_tie_does_not_create_a_bridge():
    h = relation_horizon([-2.0**-54, 1.0, 1.5, 2.0], 1)
    assert h["graph"]["distances"][0][1] == 1
    assert h["arrivals"][0] == [0, None, None, None]
    assert h["components"] == [[0], [1, 2, 3]]


def test_coincident_parts_still_need_a_round():
    h = relation_horizon([1, 1, 2, 2], 0)
    assert h["arrivals"][0] == [0, 1, None, None]
    assert h["convergence"] == 1
