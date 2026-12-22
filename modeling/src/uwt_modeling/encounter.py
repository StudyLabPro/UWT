"""Finite-body closest approach and the extra range needed to resolve depth."""

from __future__ import annotations

import numpy as np


def encounter(tracks, radii, times):
    """Two linear paths with shape (body, endpoint, XYZ), in metres and seconds.

    Compare clearances for physical spheres and orthographically projected
    disks. The two minima need not occur at the same instant. An entire
    interval of minima is represented by its earliest event and a flag.
    """
    lines, sizes, limits = (np.asarray(v, dtype=float) for v in (tracks, radii, times))
    if lines.shape != (2, 2, 3) or sizes.shape != (2,) or limits.shape != (2,):
        raise ValueError("expected two 3D paths, two radii and a time interval")
    if not all(np.isfinite(v).all() for v in (lines, sizes, limits)):
        raise ValueError("nonfinite observation")
    if np.any(sizes < 0) or limits[0] >= limits[1]:
        raise ValueError("expected nonnegative radii and increasing times")

    def minimum(paths):
        first, last = paths[1] - paths[0]
        change = last - first
        length2 = change @ change
        fraction = 0.0 if not length2 else np.clip(-(first @ change) / length2, 0, 1)
        centres = paths[:, 0] + fraction * (paths[:, 1] - paths[:, 0])
        distance = np.linalg.norm(first + fraction * change)
        gap = distance - sizes.sum()
        return {"time_s": float(limits[0] + fraction * (limits[1] - limits[0])),
                "all_times": bool(not length2), "centres_m": centres.tolist(),
                "midpoint_m": centres.mean(axis=0).tolist(),
                "distance_m": float(distance), "clearance_m": float(gap),
                "contact": bool(gap <= 0)}

    with np.errstate(over="raise", invalid="raise", divide="raise", under="raise"):
        space = minimum(lines)
        screen = minimum(lines[:, :, :2])
    return {"space": space, "screen": screen,
            "apparent_only": screen["contact"] and not space["contact"]}


def plane(anchors):
    """Unit normal of a non-collinear triangle in metres."""
    points = np.asarray(anchors, dtype=float)
    if points.shape != (3, 3) or not np.isfinite(points).all():
        raise ValueError("expected three finite 3D anchors")
    ab, ac = points[1:] - points[0]
    vector = np.cross(ab, ac)
    length = np.linalg.norm(vector)
    if length < 1e-8:
        raise ValueError("collinear anchors do not determine a plane")
    return vector / length


def mirror_positions(anchors, ranges):
    """Recover both positions compatible with three exact labelled ranges."""
    points = np.asarray(anchors, dtype=float)
    normal = plane(points)
    lengths = np.asarray(ranges, dtype=float)
    if lengths.shape != (3,) or not np.isfinite(lengths).all() or np.any(lengths < 0):
        raise ValueError("expected three nonnegative finite labelled ranges")
    edges = points[1:] - points[0]
    rhs = (np.sum(edges**2, axis=1) + lengths[0]**2 - lengths[1:]**2) / 2
    offset = np.linalg.solve(np.vstack((edges, normal)), np.append(rhs, 0.0))
    height2 = lengths[0]**2 - offset @ offset
    if height2 < -1e-12 * max(1, lengths[0]**2):
        raise ValueError("no real position fits the three ranges")
    height = np.sqrt(max(0.0, height2))
    return points[0] + offset + np.array([-height, height])[:, None] * normal


def choose_anchor(anchors, options):
    """Maximum height above or below the plane. Input order breaks ties."""
    points = np.asarray(anchors, dtype=float)
    normal = plane(points)
    candidates = np.asarray(options, dtype=float)
    if (candidates.ndim != 2 or candidates.shape[1] != 3 or not len(candidates)
            or not np.isfinite(candidates).all()):
        raise ValueError("expected at least one finite 3D query location")
    return int(np.argmax(np.abs((candidates - points[0]) @ normal)))


def compatible(positions, anchor, readings, tolerance):
    """Mask of positions compatible with each additional bounded reading."""
    scenarios, point, values = (np.asarray(v, dtype=float) for v in (positions, anchor, readings))
    if scenarios.shape != (2, 3) or point.shape != (3,) or values.ndim != 1 or not len(values):
        raise ValueError("expected two positions, one anchor and a series of readings")
    if not all(np.isfinite(v).all() for v in (scenarios, point, values, tolerance)):
        raise ValueError("nonfinite query")
    if np.any(values < 0) or tolerance < 0:
        raise ValueError("negative reading or tolerance")
    predicted = np.linalg.norm(scenarios - point, axis=1)
    mask = np.abs(values[:, None] - predicted) <= tolerance + 1e-8
    if not np.all(mask.any(axis=1)):
        raise ValueError("additional reading excludes both positions")
    return mask
