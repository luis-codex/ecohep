import numpy as np
import pytest

from ecohep.cms_rounding import audit, half_step
from ecohep.csv_source import Batch


def test_rounding_propagation_accounts_for_negative_squared_mass_and_flags_bad_reference():
    np.testing.assert_allclose(
        half_step(np.array([0.0, 9.8765, -1000.0])), [5e-5, 5e-5, 5e-3]
    )
    rows = [
        (100.0, 100.001, 0.0, 0.0, 10.0, 10.0, 0.0, 0.0),
        (5.0, 0.0, 0.0, 0.0, 5.0, 0.0, 0.0, 0.0),
    ]
    batch = Batch(rows, [(7, 48), (7, 49)], [0.01, 30.0], "")
    stats = audit(batch)
    assert stats["events"] == 2
    assert stats["within_rounding_envelope"] == 1
    assert stats["discrepancies"] == stats["discrepancy_masses_gev"]["count"] == 2
    assert stats["discrepancies_within_rounding_envelope"] == 1
    assert (
        stats["invalid_within_rounding_envelope"] == stats["invalid_calculations"] == 1
    )
    assert stats["invalid_examples"][0]["mass_squared_gev2"] == pytest.approx(-0.220001)
    assert stats["invalid_examples"][0]["mass_high_gev"] > 0.01
    assert stats["worst_relative"]["event"] == 49


def test_overflow_is_reported_as_an_invalid_calculation():
    batch = Batch([(1e308, 0.0, 0.0, 0.0, 1e308, 0.0, 0.0, 0.0)], [(7, 50)], [10.0], "")
    stats = audit(batch)
    assert stats["invalid_calculations"] == stats["discrepancies"] == 1
    assert stats["within_rounding_envelope"] == 0
    assert stats["invalid_examples"][0]["mass_squared_gev2"] is None
    assert stats["invalid_examples"][0]["mass_high_gev"] is None
