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


def range_extremes(anchors: np.ndarray, visible: np.ndarray) -> dict:
    """Resolve the last range of a 3D four-anchor map up to reflections.

    Inputs are the six anchor separations and the first three tag ranges.
    Exact data give sharp extrema, including with collinear landmarks. If
    the landmark observations are noisy, the output is a fit, not a bound.
    """
    a = _matrix(anchors)
    r = np.asarray(visible, dtype=float)
    if a.shape != (4, 4) or r.shape != (3,) or not np.isfinite(r).all() or (r < 0).any():
        raise ValueError("expected four anchors and three finite nonnegative ranges")

    with np.errstate(over="raise", invalid="raise", divide="raise"):
        # Find centred coordinates X of the three known landmarks.
        centre = np.eye(3) - np.ones((3, 3)) / 3
        gram = -0.5 * centre @ (a[:3, :3] ** 2) @ centre
        eig, vectors = np.linalg.eigh(gram)
        if eig[0] < -eig[-1] * 1e-12:
            raise ValueError("inconsistent landmark triangle")
        keep = eig > eig[-1] * 1e-12
        lam, basis = eig[keep], vectors[:, keep]
        x = basis * np.sqrt(lam)
        norms = np.sum(x**2, axis=1)

        # d_i^2 - |X_i|^2 = |p|^2 - 2 X_i.p, for the tag and anchor 4.
        observed = np.stack((r, a[3, :3]))
        offsets = observed**2 - norms
        projected = -0.5 * (offsets - offsets.mean(axis=1, keepdims=True)) @ basis / np.sqrt(lam)
        height2 = offsets.mean(axis=1) - np.sum(projected**2, axis=1)
        heights = np.sqrt(np.maximum(height2, 0))
        fitted = np.sqrt(np.sum((x - projected[:, None, :]) ** 2, axis=2) + heights[:, None] ** 2)
        rms = np.sqrt(np.mean((fitted - observed) ** 2, axis=1))
        if rms[1] > 1e-8:
            raise ValueError("inconsistent fourth anchor")
        base = np.linalg.norm(projected[0] - projected[1])
        low = np.hypot(base, heights[0] - heights[1])
        high = np.hypot(base, heights[0] + heights[1])
    return {"min_m": float(low), "max_m": float(high),
            "rank": len(lam), "visible_rms_m": float(rms[0])}
