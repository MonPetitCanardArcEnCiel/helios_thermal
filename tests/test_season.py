from __future__ import annotations

import numpy as np

from helios_thermal.season import compute_day_length_hours
from helios_thermal.season import compute_solar_declination


def test_compute_solar_declination_at_summer_solstice() -> None:
    declination = compute_solar_declination(172)
    assert np.isclose(np.degrees(declination), 23.44, atol=0.5)


def test_compute_solar_declination_at_winter_solstice() -> None:
    declination = compute_solar_declination(355)
    assert np.isclose(np.degrees(declination), -23.44, atol=0.5)


def test_compute_day_length_hours_is_longer_in_summer_for_northern_hemisphere() -> None:
    summer_day_length = compute_day_length_hours(latitude_deg=45.0, day_of_year=172)
    winter_day_length = compute_day_length_hours(latitude_deg=45.0, day_of_year=355)
    assert summer_day_length > winter_day_length


def test_compute_day_length_hours_is_twelve_at_equinox_on_equator() -> None:
    day_length = compute_day_length_hours(latitude_deg=0.0, day_of_year=80)
    assert np.isclose(day_length, 12.0, atol=0.1)
