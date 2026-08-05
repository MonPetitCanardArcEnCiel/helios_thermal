from __future__ import annotations

import numpy as np

from helios_thermal.solar import compute_solar_elevation_factor
from helios_thermal.solar import compute_sun_angle
from helios_thermal.solar import compute_surface_irradiance


def test_compute_sun_angle_solar_noon_is_pi_over_2() -> None:
    theta = compute_sun_angle(6.0, day_length_hours=12.0)
    assert np.isclose(theta, np.pi / 2)


def test_compute_sun_angle_night_hour_is_in_night_range() -> None:
    theta = compute_sun_angle(18.0, day_length_hours=12.0)
    assert np.pi <= theta <= 2 * np.pi


def test_compute_solar_elevation_factor_is_zero_at_night() -> None:
    assert compute_solar_elevation_factor(1.5 * np.pi) == 0.0


def test_compute_solar_elevation_factor_is_one_at_zenith() -> None:
    assert np.isclose(compute_solar_elevation_factor(np.pi / 2), 1.0)


def test_compute_surface_irradiance_is_zero_at_night() -> None:
    irradiance = compute_surface_irradiance(20.0, peak_irradiance=1000.0, day_length_hours=12.0)
    assert irradiance == 0.0


def test_compute_surface_irradiance_is_peak_at_solar_noon() -> None:
    irradiance = compute_surface_irradiance(6.0, peak_irradiance=1000.0, day_length_hours=12.0)
    assert np.isclose(irradiance, 1000.0)
