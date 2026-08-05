from __future__ import annotations

import numpy as np


def compute_solar_declination(day_of_year: int) -> float:
    """Compute the solar declination angle for a day of year.

    Uses Cooper's standard approximation.

    Args:
        day_of_year: Day of year, 1-365.

    Returns:
        Solar declination, radians (positive northern-hemisphere summer).
    """
    return np.radians(23.44) * np.sin(2.0 * np.pi * (284 + day_of_year) / 365.0)


def compute_day_length_hours(latitude_deg: float, day_of_year: int) -> float:
    """Compute the daytime length for a latitude and day of year.

    Uses the standard sunrise-hour-angle formula, clamped to handle polar
    day/night (permanent day or night at extreme latitudes).

    Args:
        latitude_deg: Site latitude, degrees (positive = northern hemisphere).
        day_of_year: Day of year, 1-365.

    Returns:
        Daytime length, hours (0-24).
    """
    latitude = np.radians(latitude_deg)
    declination = compute_solar_declination(day_of_year)
    cos_hour_angle = -np.tan(latitude) * np.tan(declination)
    cos_hour_angle_clamped = np.clip(cos_hour_angle, -1.0, 1.0)
    hour_angle = np.arccos(cos_hour_angle_clamped)
    return 24.0 * hour_angle / np.pi


def compute_max_elevation_factor(latitude_deg: float, day_of_year: int) -> float:
    """Compute a 0-1 scaling factor for peak solar elevation at solar noon.

    Based on `cos(latitude - declination)`, so the factor is 1 when the sun
    is directly overhead at solar noon and decreases toward 0 as latitude
    and declination diverge.

    Args:
        latitude_deg: Site latitude, degrees (positive = northern hemisphere).
        day_of_year: Day of year, 1-365.

    Returns:
        Peak elevation scaling factor, 0-1.
    """
    latitude = np.radians(latitude_deg)
    declination = compute_solar_declination(day_of_year)
    return max(np.cos(latitude - declination), 0.0)
