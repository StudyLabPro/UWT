"""Адаптер Balansis (АКТ — теория абсолютной компенсации).

Суммы и матричные произведения используют точное накопление с одним
округлением на выходное значение. Повторное накопление с вычитанием
округлённого результата даёт оценку остатка без редукций NumPy.

Поэлементные сложение и умножение выполняет Balansis. Деление и
трансцендентные функции выполняет NumPy без компенсации.
"""
from __future__ import annotations

import numpy as np

from balansis.array import exact_matmul, exact_sum
from balansis.numpy_integration import (
    compensated_array_add as _bal_add,
    compensated_array_multiply as _bal_mul,
)

_ELEMENTWISE = {"exp": np.exp, "cos": np.cos, "sin": np.sin, "sqrt": np.sqrt, "log": np.log}


def compensated_sum(values: np.ndarray) -> tuple[float, float]:
    """Сумма всех элементов и модуль остатка её округления."""
    total, error = compensated_axis_sum(np.asarray(values, dtype=float).ravel())
    return float(total), float(error)


def compensated_axis_sum(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Суммы по последней оси и модули остатков их округления."""
    values = np.asarray(values, dtype=float)
    totals = exact_sum(values, axis=-1)
    extended = np.concatenate((values, -totals[..., None]), axis=-1)
    return totals, np.abs(exact_sum(extended, axis=-1))


def compensated_matmul(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, float]:
    """Вещественное матричное произведение и максимум модулей остатков."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    result = exact_matmul(a, b)
    # Accumulate AB - result with one rounding per entry. Extend along the
    # smaller output dimension to bound the size of the identity matrix.
    rows, cols = result.shape
    if rows <= cols:
        left = np.hstack((a, np.eye(rows)))
        right = np.vstack((b, -result))
    else:
        left = np.hstack((a, -result))
        right = np.vstack((b, np.eye(cols)))
    residual = exact_matmul(left, right)
    return result, float(np.abs(residual).max(initial=0))


def compensated_complex_matmul(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, float]:
    """Комплексное матричное произведение как четыре вещественных ACT-GEMM."""
    a = np.asarray(a)
    b = np.asarray(b)
    real_real, c1 = compensated_matmul(a.real, b.real)
    imag_imag, c2 = compensated_matmul(a.imag, b.imag)
    real_imag, c3 = compensated_matmul(a.real, b.imag)
    imag_real, c4 = compensated_matmul(a.imag, b.real)
    real = compensated_elementwise_add(real_real, -imag_imag)
    imag = compensated_elementwise_add(real_imag, imag_real)
    return real + 1j * imag, max(c1, c2, c3, c4)


def compensated_elementwise_add(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Поэлементное компенсированное сложение (Kahan two-sum, векторизовано)."""
    return _bal_add(a, b)


def compensated_elementwise_multiply(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Поэлементное компенсированное умножение (overflow-safe, векторизовано)."""
    return _bal_mul(a, b)


def compensated_elementwise_divide(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Поэлементное деление — RAW numpy, компенсация НЕ применяется.

    Несмотря на префикс ``compensated_`` (сохранён ради стабильности API),
    это обычное IEEE-754 деление ``a / b`` без какой-либо коррекции ошибки
    округления: в Balansis нет компенсированного float-векторного деления.
    Компенсируются в этом адаптере только суммы/GEMM/сложение/умножение.
    Знаменатели гарантируются вызывающим (ненулевые).
    """
    return np.asarray(a, dtype=float) / np.asarray(b, dtype=float)


def compensated_elementwise(op: str, values: np.ndarray) -> np.ndarray:
    """Поэлементные exp/cos/sin/sqrt/log — RAW numpy, компенсация НЕ применяется.

    Несмотря на префикс ``compensated_`` (сохранён ради стабильности API),
    это прямые вызовы ``np.exp``/``np.cos``/``np.sin``/``np.sqrt``/``np.log``
    без коррекции ошибки округления: компенсированных float-векторных
    трансцендентных функций в Balansis нет. Компенсируются в этом адаптере
    только суммы/GEMM/сложение/умножение.
    """
    func = _ELEMENTWISE.get(op)
    if func is None:
        raise ValueError(f"unsupported compensated elementwise op: {op!r}")
    return func(np.asarray(values, dtype=float))
