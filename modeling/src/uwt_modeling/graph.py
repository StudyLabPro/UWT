"""A four-part proximity graph in the one-dimensional additive UWT model."""

from collections import deque
from itertools import combinations
from math import isfinite
from numbers import Real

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
