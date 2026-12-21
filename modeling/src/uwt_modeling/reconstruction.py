"""Labelled distance recovery. The estimators never see the scoring target."""

from __future__ import annotations

import numpy as np

from .structures import RelationSpace


def distances(positions: np.ndarray) -> np.ndarray:
    p = np.asarray(positions, dtype=float)
    if p.ndim != 2 or len(p) < 2 or not p.shape[1] or not np.isfinite(p).all():
        raise ValueError("expected at least two finite positions of equal positive dimension")
    space = RelationSpace(modulus=None, dim=p.shape[1])
    with np.errstate(over="raise", invalid="raise"):
        return space.metric_projection(p[None, :, :] - p[:, None, :])


def signed_root(offsets: np.ndarray) -> np.ndarray:
    """Row i is the displacement from vertex 0 to vertex i+1."""
    a = np.asarray(offsets, dtype=float)
    if a.ndim != 2:
        raise ValueError("expected a displacement matrix")
    return distances(np.vstack((np.zeros((1, a.shape[1])), a)))


def _matrix(a: np.ndarray) -> np.ndarray:
    d = np.asarray(a, dtype=float)
    if d.ndim != 2 or len(d) < 2 or d.shape[0] != d.shape[1]:
        raise ValueError("expected a square matrix with at least two vertices")
    if not np.isfinite(d).all() or (d < 0).any() or d.diagonal().any() or not np.array_equal(d, d.T):
        raise ValueError("expected finite symmetric nonnegative entries with zero diagonal")
    return d


def classical_mds(observed: np.ndarray, dim: int) -> np.ndarray:
    """Project dissimilarities onto the leading positive Gram eigenspace."""
    d = _matrix(observed)
    if type(dim) is not int or not 1 <= dim < len(d):
        raise ValueError("dimension must be an integer from 1 to n-1")
    scale = d.max()
    if scale == 0:
        return d.copy()
    q = (d / scale) ** 2
    means = q.mean(axis=1)
    gram = -0.5 * (q - (means[:, None] + means[None, :]) + means.mean())
    values, vectors = np.linalg.eigh(gram)
    points = vectors[:, -dim:] * np.sqrt(values[-dim:].clip(min=0))
    return distances(points) * scale


def midranks(observed: np.ndarray) -> np.ndarray:
    """Transmit ordinal information only, treating tied dissimilarities equally."""
    d = _matrix(observed)
    pairs = np.triu_indices(len(d), 1)
    _, labels, counts = np.unique(d[pairs], return_inverse=True, return_counts=True)
    ranks = counts.cumsum() - (counts - 1) / 2
    out = np.zeros_like(d)
    out[pairs] = ranks[labels] / labels.size
    return out + out.T


def hops(adjacency: np.ndarray) -> np.ndarray | None:
    """Hop distances, with explicit failure for disconnected observations."""
    a = _matrix(adjacency)
    if ((a != 0) & (a != 1)).any():
        raise ValueError("only a binary proximity graph is allowed")
    path = np.where(a, 1.0, np.inf)
    np.fill_diagonal(path, 0.0)
    for k in range(len(a)):
        np.minimum(path, path[:, k, None] + path[None, k, :], out=path)
    return path if np.isfinite(path).all() else None


def score(truth: np.ndarray, estimate: np.ndarray, *, fit_scale: bool) -> dict:
    """Relative shape loss with explicit oracle calibration if units are missing."""
    truth, estimate = _matrix(truth), _matrix(estimate)
    if truth.shape != estimate.shape:
        raise ValueError("mismatched vertex counts")
    pairs = np.triu_indices(len(truth), 1)
    d, e = truth[pairs], estimate[pairs]
    if not d.any():
        raise ValueError("all true event positions coincide")
    scale = 1.0
    if fit_scale:
        scale = float((d @ e) / (e @ e)) if e.any() else 0.0
    error = np.linalg.norm(d - scale * e) / np.linalg.norm(d)
    return {"loss": float(error), "scale": scale}
