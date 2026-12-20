"""A four-part proximity graph in the one-dimensional additive UWT model."""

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
