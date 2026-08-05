from __future__ import annotations

import numpy as np

from helios_thermal.atmosphere import compute_airmass_factor
from helios_thermal.atmosphere import compute_reflection_coefficient
from helios_thermal.atmosphere import compute_shortwave_absorption_coefficient


def test_compute_airmass_factor_is_one_at_zenith() -> None:
    airmass = compute_airmass_factor(np.pi / 2, min_sin_elevation=0.05)
    assert np.isclose(airmass, 1.0)


def test_compute_airmass_factor_increases_near_horizon() -> None:
    airmass_zenith = compute_airmass_factor(np.pi / 2, min_sin_elevation=0.05)
    airmass_low_angle = compute_airmass_factor(0.1, min_sin_elevation=0.05)
    assert airmass_low_angle > airmass_zenith


def test_compute_reflection_coefficient_is_bounded() -> None:
    coefficient = compute_reflection_coefficient(0.01, base_reflection=0.06, min_sin_elevation=0.05)
    assert 0.0 <= coefficient <= 1.0


def test_compute_shortwave_absorption_coefficient_is_bounded() -> None:
    coefficient = compute_shortwave_absorption_coefficient(0.01, base_absorption=0.10, min_sin_elevation=0.05)
    assert 0.0 <= coefficient <= 1.0
