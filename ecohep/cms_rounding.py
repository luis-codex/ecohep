"""Compare published CMS masses with the CSV quantization envelope."""

import numpy as np

from .dimuon import CMS_ATOL, CMS_RTOL, HIGH, LOW, mass_errors, prepare, vectorized


def half_step(values):
    """Half a unit at the coarser of four decimals and six significant digits."""
    magnitude = np.maximum(np.abs(values), 10.0)
    return 0.5 * np.power(10.0, np.floor(np.log10(magnitude)) - 5)


def audit(batch, size=None):
    rows = batch.rows[:size]
    masses = np.asarray(batch.published[:size], dtype=np.float64)
    columns = prepare(rows, vectorized)
    calculated = vectorized(columns).masses
    _, mismatches = mass_errors(calculated, masses, CMS_ATOL, CMS_RTOL)

    with np.errstate(over="ignore", invalid="ignore"):
        total = columns[:4] + columns[4:]
        component_radius = half_step(columns[:4]) + half_step(columns[4:])
        energy, x, y, z = np.square(total)
        mass_squared = energy - (x + y + z)
        # Linearize each squared term and sum absolute contributions for a worst-case radius.
        radius = (2 * np.abs(total) * component_radius).sum(axis=0)
        upper_squared = mass_squared + radius
        lower = np.sqrt(np.maximum(0, mass_squared - radius))
        upper = np.sqrt(np.maximum(0, upper_squared))
    physical_band = np.isfinite(lower) & np.isfinite(upper) & (upper_squared >= 0)
    published_radius = half_step(masses)
    overlaps = (
        physical_band
        & (masses >= 0)
        & (lower <= masses + published_radius)
        & (upper >= masses - published_radius)
    )
    invalid = ~np.isfinite(calculated)
    relative = np.full(masses.shape, -np.inf)
    finite_nonzero = ~invalid & (masses != 0)
    np.divide(
        np.abs(calculated - masses), np.abs(masses), out=relative, where=finite_nonzero
    )

    def finite_number(value):
        return float(value) if np.isfinite(value) else None

    def example(index):
        return {
            "run": batch.ids[index][0],
            "event": batch.ids[index][1],
            "published_gev": float(masses[index]),
            "calculated_gev": None if invalid[index] else float(calculated[index]),
            "mass_squared_gev2": finite_number(mass_squared[index]),
            "rounding_radius_gev2": finite_number(radius[index]),
            "mass_low_gev": float(lower[index]) if physical_band[index] else None,
            "mass_high_gev": float(upper[index]) if physical_band[index] else None,
            "within_rounding_envelope": bool(overlaps[index]),
        }

    outliers = masses[mismatches]
    worst = int(relative.argmax())
    return {
        "events": len(rows),
        "within_rounding_envelope": int(overlaps.sum()),
        "discrepancies": len(mismatches),
        "discrepancies_within_rounding_envelope": int(overlaps[mismatches].sum()),
        "invalid_calculations": int(invalid.sum()),
        "invalid_within_rounding_envelope": int((invalid & overlaps).sum()),
        "discrepancy_masses_gev": {
            "count": int(outliers.size),
            "median": float(np.median(outliers)) if outliers.size else None,
            "max": float(outliers.max()) if outliers.size else None,
            "selected": int(((LOW <= outliers) & (outliers <= HIGH)).sum()),
        },
        "worst_relative": {**example(worst), "relative_error": float(relative[worst])}
        if finite_nonzero.any()
        else None,
        "invalid_examples": [example(index) for index in np.flatnonzero(invalid)[:5]],
        "outside_envelope_examples": [
            example(index) for index in np.flatnonzero(~overlaps)[:5]
        ],
    }
