from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class RelationSpace:
    """Relations on a periodic lattice or, with modulus=None, an additive space."""

    modulus: int | None
    dim: int
    ell0: float = 1.0

    def compose(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        total = a + b
        return total if self.modulus is None else total % self.modulus

    def shortest(self, a: np.ndarray) -> np.ndarray:
        if self.modulus is None:
            return a
        return ((a + self.modulus // 2) % self.modulus) - self.modulus // 2

    def rho(self, a: np.ndarray) -> np.ndarray:
        if self.modulus is None and self.dim == 1:
            # Squaring a scalar to compute its norm can overflow or underflow.
            return self.ell0 * np.abs(a[..., 0])
        return self.ell0 * np.linalg.norm(self.shortest(a), axis=-1)

    def metric_projection(self, relations: np.ndarray) -> np.ndarray:
        return self.rho(relations)
