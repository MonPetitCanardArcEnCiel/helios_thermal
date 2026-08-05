from __future__ import annotations

import numpy as np


def compute_sun_angle(
    hour_of_day: np.ndarray | float, day_length_hours: float = 12.0
) -> np.ndarray | float:
    """Map hour-of-day to a sun angle theta in [0, 2*pi).

    `hour_of_day = 0` is defined as sunrise (not midnight), for simplicity.
    `theta` in `[0, pi]` spans daytime, linearly from sunrise (`theta=0`) to
    solar noon (`theta=pi/2`) to sunset (`theta=pi`). `theta` in `[pi, 2*pi]`
    spans night, during which elevation is clamped to 0 by
    [compute_solar_elevation_factor][helios_thermal.solar.compute_solar_elevation_factor].

    Args:
        hour_of_day: Hour(s) since sunrise, any real value (wrapped mod 24).
        day_length_hours: Length of daytime, hours (0-24).

    Returns:
        Sun angle theta in [0, 2*pi), same shape as `hour_of_day`.
    """
    hour = np.mod(hour_of_day, 24.0)
    night_length_hours = 24.0 - day_length_hours
    is_day = hour < day_length_hours
    theta_day = np.pi * (hour / day_length_hours)
    theta_night = np.pi + np.pi * ((hour - day_length_hours) / night_length_hours)
    return np.where(is_day, theta_day, theta_night)


def compute_solar_elevation_factor(theta: np.ndarray | float) -> np.ndarray | float:
    """Compute the normalized solar elevation factor for a sun angle.

    Args:
        theta: Sun angle in radians, as returned by
            [compute_sun_angle][helios_thermal.solar.compute_sun_angle].

    Returns:
        `max(sin(theta), 0)`, i.e. 0 for `theta` in `[pi, 2*pi]` (night).
    """
    return np.maximum(np.sin(theta), 0.0)


def compute_surface_irradiance(
    hour_of_day: np.ndarray | float,
    peak_irradiance: float,
    day_length_hours: float = 12.0,
) -> np.ndarray | float:
    """Compute clear-sky surface solar irradiance with no atmosphere.

    Args:
        hour_of_day: Hour(s) since sunrise (wrapped mod 24).
        peak_irradiance: Clear-sky peak irradiance at solar noon, W/m^2.
        day_length_hours: Length of daytime, hours (0-24).

    Returns:
        Surface irradiance, W/m^2 (0 at night).
    """
    theta = compute_sun_angle(hour_of_day, day_length_hours)
    return peak_irradiance * compute_solar_elevation_factor(theta)
