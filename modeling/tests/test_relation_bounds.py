"""Exact independent endpoint oracle. No rounded subtraction in the reference."""

from fractions import Fraction
from itertools import combinations, product
import json
from math import inf, isfinite, nan, nextafter
from random import Random
from struct import unpack
from sys import float_info

import pytest

from uwt_modeling import relation_bounds, relation_graph


MAX = float_info.max
TINY = nextafter(0., 1.)


def check(offsets, radius, errors):
    report = relation_bounds(offsets, radius, errors)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert set(report) == {"edges", "absent", "uncertain", "intervals"}
    pairs = [list(pair) for pair in combinations(range(4), 2)]
    assert [record["pair"] for record in report["intervals"]] == pairs
    expected = {"edges": [], "absent": [], "uncertain": []}
    windows = [(Fraction(x) - Fraction(e), Fraction(x) + Fraction(e))
               for x, e in zip(offsets, errors)]
    for record in report["intervals"]:
        i, j = record["pair"]
        a, b = windows[i], windows[j]
        # Gap between disjoint closed windows or zero on overlap.
        low = max(0, b[0] - a[1], a[0] - b[1])
        high = max(abs(p - q) for p, q in product(a, b))
        state = "edges" if high <= radius else "absent" if low > radius else "uncertain"
        expected[state].append([i, j])
        # Verify the tightest representable enclosure, including exact endpoints.
        lower, upper = record["lower"], record["upper"]
        assert 0 <= lower <= low < nextafter(lower, inf)
        if high > MAX:
            assert upper is None
        else:
            assert nextafter(upper, -inf) < high <= upper
    for state in expected:
        assert report[state] == expected[state]
    return report


def test_point_limit_preserves_existing_edges_including_rounded_ties():
    xs = [-2.0**-54, 1., -1., 2.0**-54]
    result = check(xs, 1., [0.] * 4)
    assert result["edges"] == relation_graph(xs, 1.)["edges"]
    assert not result["uncertain"]
    assert [0, 1] in result["absent"]
    assert result["intervals"][0]["lower"] == 1.


def test_endpoint_contact_and_positive_uncertainty_are_distinct():
    result = check([0., .75, 1.25, 2.], 1., [0., .25, .25, .25])
    assert [0, 1] in result["edges"]
    assert [0, 2] in result["uncertain"]
    assert [0, 3] in result["absent"]


def test_tiny_measurement_error_can_change_status_at_a_large_boundary():
    result = check([0., 1., -1., TINY], 1., [0., TINY, 0., 0.])
    assert [0, 1] in result["uncertain"]
    assert [0, 2] in result["edges"]
    assert [2, 3] in result["absent"]


def test_overlap_and_coincidence_at_radius_zero():
    result = check([0., -0., 1., 2.], 0., [0., 0., 1., 0.])
    assert result["edges"] == [[0, 1]]
    assert [0, 2] in result["uncertain"]
    assert [2, 3] in result["uncertain"]


@pytest.mark.parametrize("xs,radius,errors", [
    ([MAX, -MAX, MAX, 0.], MAX, [0., 0., MAX, MAX]),
    ([0., MAX, -TINY, MAX], MAX, [0., TINY, 0., 0.]),
    ([0., TINY, 2*TINY, 3*TINY], TINY, [TINY, 0., TINY, 2*TINY]),
    ([1., -1., 0., -0.], 1., [MAX, MAX, MAX, MAX]),
    ([-MAX, MAX, 1., 2.], MAX, [MAX, 0., 1., TINY]),
    ([0., 2., 0., 2.], 1., [1., TINY, 1., 0.]),
])
def test_extremes(xs, radius, errors):
    check(xs, radius, errors)


def test_random_binary64_against_exact_window_endpoints():
    rng = Random(23914)

    def sample():
        while True:
            x, = unpack(">d", rng.randbytes(8))
            if isfinite(x):
                return x

    for _ in range(128):
        xs = [sample() for _ in range(4)]
        errors = [abs(sample()) for _ in range(4)]
        check(xs, abs(sample()), errors)


@pytest.mark.parametrize("bad", [inf, -inf, nan, True, "1", None])
def test_invalid_scalars(bad):
    expected = ValueError if isinstance(bad, float) else TypeError
    for arg in range(3):
        args = [[0.] * 4, 0., [0.] * 4]
        if arg == 1:
            args[arg] = bad
        else:
            args[arg][2] = bad
        with pytest.raises(expected):
            relation_bounds(*args)


@pytest.mark.parametrize("xs,radius,errors", [
    ([0] * 3, 1, [0] * 4), ([0] * 4, 0, [0] * 5),
    ([0] * 4, -TINY, [0] * 4), ([0] * 4, 1, [0, 0, -TINY, 0]),
])
def test_invalid_sizes_or_negative_widths(xs, radius, errors):
    with pytest.raises(ValueError):
        relation_bounds(xs, radius, errors)
