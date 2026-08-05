from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

from helios_thermal.atmosphere import compute_atmosphere_absorbed_longwave
from helios_thermal.atmosphere import compute_atmosphere_absorbed_shortwave
from helios_thermal.atmosphere import compute_atmosphere_back_radiation
from helios_thermal.atmosphere import compute_atmosphere_cooling_flux
from helios_thermal.atmosphere import compute_atmosphere_temperature_rate
from helios_thermal.atmosphere import compute_convective_flux
from helios_thermal.atmosphere import compute_ground_level_irradiance
from helios_thermal.atmosphere import compute_reflection_coefficient
from helios_thermal.atmosphere import compute_shortwave_absorption_coefficient
from helios_thermal.config import SimulationConfig
from helios_thermal.ground import compute_ground_emitted_longwave
from helios_thermal.ground import compute_ground_temperature_rate
from helios_thermal.season import compute_day_length_hours
from helios_thermal.season import compute_max_elevation_factor
from helios_thermal.solar import compute_solar_elevation_factor
from helios_thermal.solar import compute_sun_angle

SECONDS_PER_DAY = 86400.0
SECONDS_PER_HOUR = 3600.0
DEFAULT_DAY_LENGTH_HOURS = 12.0


@dataclass
class SimulationResult:
    """Time series produced by [run_simulation][helios_thermal.simulation.run_simulation]."""

    time_hours: np.ndarray
    """Elapsed simulation time, hours since start."""

    ground_temperature: np.ndarray
    """Ground temperature time series, K."""

    atmosphere_temperature: np.ndarray | None
    """Atmosphere temperature time series, K, or None if that phase is off."""

    toa_irradiance: np.ndarray
    """Irradiance above the local atmosphere column, W/m^2."""

    surface_irradiance: np.ndarray
    """Irradiance actually reaching the ground surface, W/m^2."""


def compute_day_of_year(t_seconds: float, config: SimulationConfig) -> int:
    """Compute the day-of-year for an absolute simulation time.

    Args:
        t_seconds: Elapsed simulation time, seconds since start.
        config: Simulation configuration.

    Returns:
        Day of year, 1-365 (wraps around after day 365).
    """
    day_index = int(t_seconds // SECONDS_PER_DAY)
    return ((config.season.start_day_of_year - 1 + day_index) % 365) + 1


def compute_hour_of_day(t_seconds: float) -> float:
    """Compute the hour-of-day (since that day's sunrise) for an absolute time.

    Args:
        t_seconds: Elapsed simulation time, seconds since start.

    Returns:
        Hour of day, 0-24.
    """
    return (t_seconds % SECONDS_PER_DAY) / SECONDS_PER_HOUR


def compute_local_solar_geometry(
    t_seconds: float, config: SimulationConfig
) -> tuple[float, float]:
    """Compute the sun angle and peak-elevation scale at an absolute time.

    When the season phase is disabled, a fixed 12h day length and full
    (unscaled) peak elevation are used, matching phase-1/2 behavior.

    Args:
        t_seconds: Elapsed simulation time, seconds since start.
        config: Simulation configuration.

    Returns:
        Tuple of `(theta, elevation_scale)`.
    """
    hour = compute_hour_of_day(t_seconds)
    if config.season.enabled:
        day_of_year = compute_day_of_year(t_seconds, config)
        day_length_hours = compute_day_length_hours(config.season.latitude_deg, day_of_year)
        elevation_scale = compute_max_elevation_factor(config.season.latitude_deg, day_of_year)
    else:
        day_length_hours = DEFAULT_DAY_LENGTH_HOURS
        elevation_scale = 1.0
    theta = compute_sun_angle(hour, day_length_hours)
    return theta, elevation_scale


def compute_irradiances(t_seconds: float, config: SimulationConfig) -> tuple[float, float]:
    """Compute TOA and ground-level irradiance at an absolute time.

    Args:
        t_seconds: Elapsed simulation time, seconds since start.
        config: Simulation configuration.

    Returns:
        Tuple of `(toa_irradiance, surface_irradiance)`, W/m^2.
    """
    theta, elevation_scale = compute_local_solar_geometry(t_seconds, config)
    elevation_factor = compute_solar_elevation_factor(theta) * elevation_scale
    toa_irradiance = config.solar.peak_irradiance * elevation_factor

    if not config.atmosphere.enabled:
        return toa_irradiance, toa_irradiance

    atmo = config.atmosphere
    reflection = compute_reflection_coefficient(theta, atmo.reflection_coefficient, atmo.min_sin_elevation)
    absorption = compute_shortwave_absorption_coefficient(
        theta, atmo.shortwave_absorption_coefficient, atmo.min_sin_elevation
    )
    surface_irradiance = compute_ground_level_irradiance(toa_irradiance, reflection, absorption)
    return toa_irradiance, surface_irradiance


def build_rhs(config: SimulationConfig):
    """Build the ODE right-hand-side function for the configured phases.

    Args:
        config: Simulation configuration.

    Returns:
        Callable `rhs(t, y) -> dy/dt` suitable for `scipy.integrate.solve_ivp`.
        `y = [T_ground]` when the atmosphere phase is disabled, or
        `y = [T_ground, T_atmosphere]` when it is enabled.
    """
    ground = config.ground
    atmo = config.atmosphere

    def rhs(t: float, y: np.ndarray) -> np.ndarray:
        t_ground = y[0]
        theta, elevation_scale = compute_local_solar_geometry(t, config)
        elevation_factor = compute_solar_elevation_factor(theta) * elevation_scale
        toa_irradiance = config.solar.peak_irradiance * elevation_factor

        if not atmo.enabled:
            surface_irradiance = toa_irradiance
            d_ground = compute_ground_temperature_rate(
                t_ground, surface_irradiance, ground.albedo, ground.emissivity, ground.heat_capacity
            )
            return np.array([d_ground])

        t_atmo = y[1]
        reflection = compute_reflection_coefficient(theta, atmo.reflection_coefficient, atmo.min_sin_elevation)
        absorption = compute_shortwave_absorption_coefficient(
            theta, atmo.shortwave_absorption_coefficient, atmo.min_sin_elevation
        )
        surface_irradiance = compute_ground_level_irradiance(toa_irradiance, reflection, absorption)

        ground_reflected_shortwave = ground.albedo * surface_irradiance
        ground_emitted_longwave = compute_ground_emitted_longwave(t_ground, ground.emissivity)

        absorbed_shortwave_atmo = compute_atmosphere_absorbed_shortwave(toa_irradiance, absorption)
        absorbed_longwave_atmo = compute_atmosphere_absorbed_longwave(
            ground_reflected_shortwave, ground_emitted_longwave, atmo.longwave_absorption_coefficient
        )
        convective_flux = compute_convective_flux(t_ground, t_atmo, atmo.convection_coefficient)
        cooling_flux = compute_atmosphere_cooling_flux(
            t_atmo, atmo.deep_atmosphere_temperature, atmo.cooling_coefficient
        )
        back_radiation = compute_atmosphere_back_radiation(
            t_atmo, atmo.emissivity, atmo.longwave_absorption_coefficient
        )

        d_ground = compute_ground_temperature_rate(
            t_ground,
            surface_irradiance,
            ground.albedo,
            ground.emissivity,
            ground.heat_capacity,
            convective_flux,
            back_radiation,
        )
        d_atmo = compute_atmosphere_temperature_rate(
            absorbed_shortwave_atmo,
            absorbed_longwave_atmo,
            convective_flux,
            cooling_flux,
            atmo.heat_capacity,
        )
        return np.array([d_ground, d_atmo])

    return rhs


def run_simulation(config: SimulationConfig) -> SimulationResult:
    """Run the ground/atmosphere thermal simulation.

    Args:
        config: Simulation configuration, controlling which phases (sun +
            ground only, plus atmosphere, plus seasonal cycle) are active.

    Returns:
        Time series of temperatures and irradiances over the simulated span.
    """
    num_days = config.season.num_days if config.season.enabled else 1
    t_span = (0.0, num_days * SECONDS_PER_DAY)

    y0 = [config.ground.initial_temperature]
    if config.atmosphere.enabled:
        y0.append(config.atmosphere.initial_temperature)

    rhs = build_rhs(config)
    t_eval = np.arange(t_span[0], t_span[1] + config.time_step_seconds, config.time_step_seconds)
    t_eval = t_eval[t_eval <= t_span[1]]

    solution = solve_ivp(
        rhs, t_span, y0, method="RK45", t_eval=t_eval, max_step=config.time_step_seconds
    )

    toa_irradiance = np.empty_like(solution.t)
    surface_irradiance = np.empty_like(solution.t)
    for index, t in enumerate(solution.t):
        toa_irradiance[index], surface_irradiance[index] = compute_irradiances(t, config)

    return SimulationResult(
        time_hours=solution.t / SECONDS_PER_HOUR,
        ground_temperature=solution.y[0],
        atmosphere_temperature=solution.y[1] if config.atmosphere.enabled else None,
        toa_irradiance=toa_irradiance,
        surface_irradiance=surface_irradiance,
    )
