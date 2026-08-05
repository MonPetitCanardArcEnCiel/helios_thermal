from __future__ import annotations

import numpy as np

from helios_thermal.atmosphere import compute_airmass_factor
from helios_thermal.atmosphere import compute_shortwave_partition_coefficients


def test_compute_airmass_factor_is_one_at_zenith() -> None:
    airmass = compute_airmass_factor(np.pi / 2, min_sin_elevation=0.05)
    assert np.isclose(airmass, 1.0)


def test_compute_airmass_factor_increases_near_horizon() -> None:
    airmass_zenith = compute_airmass_factor(np.pi / 2, min_sin_elevation=0.05)
    airmass_low_angle = compute_airmass_factor(0.1, min_sin_elevation=0.05)
    assert airmass_low_angle > airmass_zenith


def test_compute_shortwave_partition_coefficients_is_bounded_at_zenith() -> None:
    reflection, absorption = compute_shortwave_partition_coefficients(
        np.pi / 2, base_reflection=0.06, base_absorption=0.10, min_sin_elevation=0.05
    )
    assert 0.0 <= reflection <= 1.0
    assert 0.0 <= absorption <= 1.0
    assert reflection + absorption <= 1.0


def test_compute_shortwave_partition_coefficients_never_sum_above_one_near_horizon() -> None:
    reflection, absorption = compute_shortwave_partition_coefficients(
        0.01, base_reflection=0.06, base_absorption=0.10, min_sin_elevation=0.05
    )
    assert reflection + absorption <= 1.0 + 1e-9


def test_compute_shortwave_partition_coefficients_preserves_ratio_when_scaled() -> None:
    reflection, absorption = compute_shortwave_partition_coefficients(
        0.01, base_reflection=0.06, base_absorption=0.10, min_sin_elevation=0.05
    )
    assert np.isclose(reflection / absorption, 0.06 / 0.10)
