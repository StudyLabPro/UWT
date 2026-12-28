"""Sharp bounds for one target range in a five-point survey with one extra loss."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations, permutations
from math import hypot, isfinite, sqrt
from statistics import median

POINTS = range(5)
EDGES = tuple(combinations(POINTS, 2))


def _decimal(number: Fraction) -> Decimal:
    return Decimal(number.numerator) / number.denominator


@dataclass(frozen=True)
class Band:
    """Squared distance has endpoints center ± sqrt(spread)."""

    center: Fraction
    spread: Fraction

    def __post_init__(self):
        if self.spread < 0 or self.center < 0 or self.center**2 < self.spread:
            raise ValueError("impossible squared distance band")

    def bounds(self):
        c = _decimal(self.center)
        r = _decimal(self.spread).sqrt()
        upper = (c + r).sqrt()
        # Rationalising the lower extreme avoids subtracting nearly equal values.
        lower = _decimal(self.center**2 - self.spread).sqrt() / upper if upper else Decimal(0)
        return lower, upper

    def contains(self, d2, *, endpoints_only):
        delta = (d2 - self.center) ** 2
        return delta == self.spread if endpoints_only else delta <= self.spread


def _separation_sign(a, b):
    """Exact sign of |a.center - b.center| - sqrt(a.spread) - sqrt(b.spread)."""
    delta = (a.center - b.center) ** 2 - a.spread - b.spread
    if delta < 0:
        return -1
    diff = delta**2 - 4 * a.spread * b.spread
    return (diff > 0) - (diff < 0)


@dataclass(frozen=True)
class Fit:
    kind: str
    bands: tuple[Band, ...]

    def __post_init__(self):
        if len(self.bands) == 2 and _separation_sign(*self.bands) > 0:
            raise ValueError("disjoint feasible sets")

    @property
    def unique(self):
        return any(b.spread == 0 for b in self.bands) or (
            len(self.bands) == 2 and _separation_sign(*self.bands) == 0
        )

    def contains(self, d2):
        return all(b.contains(d2, endpoints_only=self.kind == "plane") for b in self.bands)

    def bounds(self):
        with localcontext() as ctx:
            ctx.prec = 64
            lows, highs = zip(*(b.bounds() for b in self.bands))
            return float(max(lows)), float(min(highs))


def identify(observed, target):
    """Use only the eight or nine observed squared distances of a consistent survey.

    Keys are ordered pairs of distinct integer vertex IDs in 0..4. The source
    survey guarantees joint realisability. This is not a noisy-distance fit.
    """
    if target not in EDGES or target in observed or set(observed) - set(EDGES):
        raise ValueError("invalid observations or disclosed target")
    missing = set(EDGES) - set(observed) - {target}
    if len(missing) > 1 or any(value <= 0 for value in observed.values()):
        raise ValueError("require eight or nine positive squared distances")
    x, y = target
    a, b, c = (i for i in POINTS if i not in target)

    def d(i, j):
        return Fraction(observed[min(i, j), max(i, j)])

    def band(o, u, v=None):
        # Orthogonal projection onto the line ou and, optionally, plane ouv.
        def dot(i, j):
            return (d(o, i) + d(o, j) - d(i, j)) / 2

        def line(i, j):
            return dot(i, u) * dot(j, u) / d(o, u)

        def cross(i):
            return dot(i, v) - line(i, v)

        height = d(o, v) - line(v, v) if v is not None else 0
        if height < 0:
            raise ValueError("inconsistent common triangle")

        def proj(i, j):
            return line(i, j) + (cross(i) * cross(j) / height if height else 0)

        rx, ry = (d(o, i) - proj(i, i) for i in (x, y))
        if min(rx, ry) < 0:
            raise ValueError("inconsistent ranges")
        return Band(d(o, x) + d(o, y) - 2 * proj(x, y), 4 * rx * ry), height

    if not missing:
        span, height = band(a, b, c)
        return Fit("plane" if height else "line", (span,))
    loss = missing.pop()
    if set(loss).intersection(target):
        o, u = (i for i in (a, b, c) if i not in loss)
        return Fit("incident", (band(o, u)[0],))
    z = next(i for i in (a, b, c) if i not in loss)
    return Fit("disjoint", tuple(band(z, i)[0] for i in loss))


def _pair(anchors, observed, order):
    """Project the observed pair onto the nearest feasible triangle."""
    a, b, target, _ = order
    length = float(anchors[a, b])
    x, y = observed
    gap = max(0.0, length - x - y, x - y - length, y - x - length) / 2
    r = x - gap if x - y > length else x + gap
    s = y - gap if y - x > length else y + gap

    def project(ra, rb):
        along = (ra**2 - rb**2 + length**2) / (2 * length)
        return along, sqrt(max(0, ra**2 - along**2))

    along, height = project(r, s)
    other, offset = project(float(anchors[a, target]), float(anchors[b, target]))
    if gap:
        # The least-squares correction lies exactly on a triangle boundary.
        height = 0.0
    near = hypot(along - other, height - offset)
    far = hypot(along - other, height + offset)
    return gap, (near + far) / 2


def two_radios(anchors, observed):
    if len(observed) != 2 or not all(isfinite(x) and x > 0 for x in observed):
        raise ValueError("require two positive visible medians")
    if anchors.shape != (4, 4) or any(
        not isfinite(anchors[i, j]) or anchors[i, j] <= 0 or anchors[i, j] != anchors[j, i]
        for i, j in combinations(range(4), 2)
    ):
        raise ValueError("require four distinct surveyed anchors")
    alternatives = [_pair(anchors, observed, order) for order in permutations(range(4))]
    best = min(score for score, _ in alternatives)
    tied = [v for score, v in alternatives if score <= best + 1e-9]
    return {"visible_rms_m": best, "tied": len(tied), "mapped_m": median(tied),
            "no_map_m": median(observed)}
