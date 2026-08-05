from __future__ import annotations

from helios_thermal.constants import STEFAN_BOLTZMANN
from helios_thermal.ground import compute_ground_emitted_longwave
from helios_thermal.ground import compute_ground_temperature_rate


def test_compute_ground_emitted_longwave_matches_stefan_boltzmann_law() -> None:
    emitted = compute_ground_emitted_longwave(300.0, emissivity=0.9)
    assert emitted == 0.9 * STEFAN_BOLTZMANN * 300.0**4


def test_compute_ground_temperature_rate_is_zero_at_radiative_equilibrium() -> None:
    albedo = 0.3
    emissivity = 0.95
    irradiance = 500.0
    absorbed = (1 - albedo) * irradiance
    equilibrium_temperature = (absorbed / (emissivity * STEFAN_BOLTZMANN)) ** 0.25

    rate = compute_ground_temperature_rate(
        equilibrium_temperature, irradiance, albedo, emissivity, heat_capacity=1e5
    )
    assert abs(rate) < 1e-8


def test_compute_ground_temperature_rate_is_positive_when_cold_and_sunny() -> None:
    rate = compute_ground_temperature_rate(250.0, 800.0, albedo=0.3, emissivity=0.95, heat_capacity=1e5)
    assert rate > 0.0


def test_compute_ground_temperature_rate_is_negative_at_night() -> None:
    rate = compute_ground_temperature_rate(300.0, 0.0, albedo=0.3, emissivity=0.95, heat_capacity=1e5)
    assert rate < 0.0
