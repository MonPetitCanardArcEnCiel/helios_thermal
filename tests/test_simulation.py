from __future__ import annotations

from helios_thermal.config import SimulationConfig
from helios_thermal.simulation import run_simulation


def test_run_simulation_surface_irradiance_is_never_negative() -> None:
    config = SimulationConfig()
    config.atmosphere.enabled = True
    config.atmosphere.reflection_coefficient = 0.5
    config.atmosphere.shortwave_absorption_coefficient = 0.5
    config.num_days = 2

    result = run_simulation(config)

    assert (result.surface_irradiance >= 0.0).all()
