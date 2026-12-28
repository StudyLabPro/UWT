"""A four-part proximity graph in the one-dimensional additive UWT model."""

from collections import deque
from itertools import combinations
from math import inf, isfinite, nextafter
from numbers import Real
from sys import float_info

from balansis import pairwise_differences

from .structures import RelationSpace


def relation_graph(
    offsets: list[float], radius: float
) -> dict[str, list[list[float]] | list[list[int]]]:
    """Project four scalar offsets and connect pairs at distance <= radius.

    Distances are rounded to binary64 for JSON. Edges use the exact differences
    of the represented inputs, including residuals at the inclusive boundary.
    Coincident offsets denote distinct vertices at zero distance.
    """
    if len(offsets) != 4:
        raise ValueError("expected exactly four offsets")
    if any(isinstance(x, bool) or not isinstance(x, Real) for x in (*offsets, radius)):
        raise TypeError("offsets and radius must be real numbers")
    radius = float(radius)
    if not isfinite(radius) or radius < 0:
        raise ValueError("radius must be finite and nonnegative")

    relations, residuals = pairwise_differences(offsets)
    space = RelationSpace(modulus=None, dim=1)
    distances = space.metric_projection(relations[..., None])
    edges = []
    for i, j in combinations(range(4), 2):
        distance = distances[i, j]
        # At a rounded tie, the residual of |r| has the sign of sign(r) * error.
        error = residuals[i, j] if relations[i, j] >= 0 else -residuals[i, j]
        if distance < radius or (distance == radius and error <= 0):
            edges.append([i, j])
    return {"distances": distances.tolist(), "edges": edges}


def _endpoint(terms: tuple[float, ...], radius: float, *, upper: bool) -> tuple[bool, float | None]:
    """Compare before rounding, then return a tight outward binary64 endpoint."""
    # Local import keeps the original point graph usable with earlier Balansis.
    from balansis import sum_sign
    from balansis.array import exact_sum

    # Since radius >= 0, clamping the lower endpoint to zero cannot change >.
    outside = sum_sign((*terms, -radius)) > 0
    try:
        rounded = float(exact_sum(terms))
    except OverflowError:
        # For a finite radius the comparison distinguishes positive from
        # negative overflow. The upper endpoint is always non-negative.
        if upper:
            return outside, None
        return outside, float_info.max if outside else 0.0
    if not upper and rounded <= 0:
        return outside, 0.0
    residual = sum_sign((*terms, -rounded))
    if upper and residual > 0:
        rounded = nextafter(rounded, inf)
    elif not upper and residual < 0:
        rounded = nextafter(rounded, -inf)
    return outside, rounded if isfinite(rounded) else None


def relation_bounds(
    offsets: list[float], radius: float, errors: list[float]
) -> dict:
    """Classify all six pairs for independent closed position intervals.

    Each actual position is in offsets[i] ± errors[i]. All inputs are
    interpreted as finite binary64 values. At the inclusive radius, edges
    are guaranteed, absent pairs impossible and uncertain pairs admit both.
    The displayed lower/upper bounds round outward. A null upper bound
    denotes a value above the largest finite binary64 number.
    """
    if len(offsets) != 4 or len(errors) != 4:
        raise ValueError("expected four offsets and four errors")
    values = (*offsets, *errors, radius)
    if any(isinstance(x, bool) or not isinstance(x, Real) for x in values):
        raise TypeError("offsets, errors and radius must be real numbers")
    numbers = tuple(map(float, values))
    if not all(map(isfinite, numbers)):
        raise ValueError("offsets, errors and radius must be finite")
    positions, widths, radius = numbers[:4], numbers[4:8], numbers[-1]
    if min(*widths, radius) < 0:
        raise ValueError("errors and radius must be nonnegative")

    result = {"edges": [], "uncertain": [], "absent": [], "intervals": []}
    for i, j in combinations(range(4), 2):
        left, right = sorted((positions[i], positions[j]))
        # Do not round either the distance or the combined error first.
        lo_out, lower = _endpoint((right, -left, -widths[i], -widths[j]), radius, upper=False)
        hi_out, upper = _endpoint((right, -left, widths[i], widths[j]), radius, upper=True)
        state = "absent" if lo_out else "uncertain" if hi_out else "edges"
        result[state].append([i, j])
        result["intervals"].append({"pair": [i, j], "lower": lower, "upper": upper})
    return result


def relation_horizon(offsets: list[float], radius: float) -> dict:
    """Predict when each part can observe each source under synchronous exchange.

    One edge takes one round. An unreachable source has no arrival time.
    Components partition the parts only at convergence. Earlier neighbourhoods
    may overlap without coinciding.
    """
    graph = relation_graph(offsets, radius)
    # Preserve the exact boundary decisions rather than thresholding the
    # rounded distances a second time.
    neighbours = [[] for _ in offsets]
    for i, j in graph["edges"]:
        neighbours[i].append(j)
        neighbours[j].append(i)

    arrivals = []
    components = []
    convergence = 0
    for origin in range(len(offsets)):
        times = [None] * len(offsets)
        times[origin] = 0
        queue = deque([origin])
        while queue:
            part = queue.popleft()
            for other in neighbours[part]:
                if times[other] is None:
                    times[other] = times[part] + 1
                    convergence = max(convergence, times[other])
                    queue.append(other)
        arrivals.append(times)
        members = [i for i, t in enumerate(times) if t is not None]
        if origin == members[0]:
            components.append(members)
    return {
        "graph": graph,
        "arrivals": arrivals,
        "components": components,
        "convergence": convergence,
    }
