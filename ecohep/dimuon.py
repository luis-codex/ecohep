"""Invariant mass, selection and numerical comparisons."""

import math
from dataclasses import dataclass
from sys import float_info

import numpy as np

MOMENTA = ("E1", "px1", "py1", "pz1", "E2", "px2", "py2", "pz2")
LOW, HIGH = 60.0, 120.0
ROUNDING_RTOL = 16 * float_info.epsilon
EQUIVALENCE_ATOL, EQUIVALENCE_RTOL = 1e-10, 1e-12
CMS_ATOL, CMS_RTOL = 0.02, 1e-3


@dataclass(frozen=True)
class Result:
    masses: list[float] | np.ndarray
    selected: list[int] | np.ndarray
    mean: float | None
    invalid: int
    clamped: int

    @property
    def count(self) -> int:
        return len(self.selected)


def reference(rows):
    masses = []
    selected = []
    total = 0.0
    invalid = clamped = 0
    for index, (e1, px1, py1, pz1, e2, px2, py2, pz2) in enumerate(rows):
        e, x, y, z = e1 + e2, px1 + px2, py1 + py2, pz1 + pz2
        energy_sq = e * e
        momentum_sq = x * x + y * y + z * z
        mass_sq = energy_sq - momentum_sq
        if not math.isfinite(mass_sq) or mass_sq < -ROUNDING_RTOL * max(
            energy_sq, momentum_sq
        ):
            mass = math.nan
            invalid += 1
        elif mass_sq < 0:
            mass = 0.0
            clamped += 1
        else:
            mass = math.sqrt(mass_sq)
        masses.append(mass)
        if LOW <= mass <= HIGH:
            selected.append(index)
            total += mass
    return Result(
        masses, selected, total / len(selected) if selected else None, invalid, clamped
    )


def vectorized(columns):
    e1, px1, py1, pz1, e2, px2, py2, pz2 = columns
    with np.errstate(over="ignore", invalid="ignore"):
        energy_sq = np.square(e1 + e2)
        momentum_sq = np.square(px1 + px2) + np.square(py1 + py2) + np.square(pz1 + pz2)
        mass_sq = energy_sq - momentum_sq
        valid = np.isfinite(mass_sq) & (
            mass_sq >= -ROUNDING_RTOL * np.maximum(energy_sq, momentum_sq)
        )
    clamped = int(np.count_nonzero(valid & (mass_sq < 0)))
    masses = np.full(mass_sq.shape, np.nan)
    np.sqrt(np.maximum(mass_sq, 0), out=masses, where=valid)
    selected = np.flatnonzero((LOW <= masses) & (masses <= HIGH))
    mean = float(masses[selected].mean()) if selected.size else None
    return Result(
        masses, selected, mean, len(mass_sq) - int(np.count_nonzero(valid)), clamped
    )


METHODS = {"python": reference, "numpy": vectorized}


def prepare(rows, method):
    if method is vectorized:
        return np.ascontiguousarray(np.asarray(rows, dtype=np.float64).reshape(-1, 8).T)
    return rows


def mass_errors(actual, expected, atol, rtol, *, equal_nan=False):
    actual, expected = np.asarray(actual), np.asarray(expected)
    matches = np.isclose(actual, expected, atol=atol, rtol=rtol, equal_nan=equal_nan)
    finite = np.isfinite(actual) & np.isfinite(expected)
    absolute = np.abs(actual[finite] - expected[finite])
    denominator = np.abs(expected[finite])
    nonzero = denominator != 0
    mismatches = np.flatnonzero(~matches)
    statistics = {
        "matching_masses": int(np.count_nonzero(matches)),
        "discrepancies": int(mismatches.size),
        "max_absolute_gev": float(absolute.max()) if absolute.size else None,
        "max_relative": float((absolute[nonzero] / denominator[nonzero]).max())
        if nonzero.any()
        else None,
    }
    return statistics, mismatches


def compare(reference_result, vector_result):
    if len(reference_result.masses) != len(vector_result.masses):
        raise ValueError("Different number of masses")
    if not np.array_equal(reference_result.selected, vector_result.selected):
        raise ValueError("Different selection positions")
    if (reference_result.invalid, reference_result.clamped) != (
        vector_result.invalid,
        vector_result.clamped,
    ):
        raise ValueError("Different invalid or clamped counts")
    stats, mismatches = mass_errors(
        vector_result.masses,
        reference_result.masses,
        EQUIVALENCE_ATOL,
        EQUIVALENCE_RTOL,
        equal_nan=True,
    )
    if mismatches.size:
        raise ValueError(
            f"Different masses at {mismatches.size} positions, first index {mismatches[0]}"
        )
    left, right = reference_result.mean, vector_result.mean
    if left is None or right is None:
        if left != right:
            raise ValueError("Different selected means")
    elif not math.isclose(
        left, right, abs_tol=EQUIVALENCE_ATOL, rel_tol=EQUIVALENCE_RTOL
    ):
        raise ValueError("Different selected means")
    return stats
