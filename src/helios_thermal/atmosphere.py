from __future__ import annotations

import numpy as np

from helios_thermal.constants import STEFAN_BOLTZMANN


def compute_airmass_factor(
    theta: np.ndarray | float, min_sin_elevation: float = 0.05
) -> np.ndarray | float:
    """Compute a simple relative air-mass factor from the sun angle.

    Approximates that a sun beam crosses a thicker slice of atmosphere at
    shallow angles: factor is 1 at zenith (`theta = pi/2`) and grows toward
    the horizon, clamped via `min_sin_elevation` to avoid division blow-up.

    Args:
        theta: Sun angle in radians.
        min_sin_elevation: Lower clamp on `sin(theta)`.

    Returns:
        Relative air-mass factor, >= 1.
    """
    sin_elevation = np.maximum(np.sin(theta), min_sin_elevation)
    return 1.0 / sin_elevation


def compute_shortwave_partition_coefficients(
    theta: np.ndarray | float,
    base_reflection: float,
    base_absorption: float,
    min_sin_elevation: float = 0.05,
) -> tuple[np.ndarray | float, np.ndarray | float]:
    """Compute the angle-dependent atmospheric reflection/absorption fractions.

    Both fractions grow with air mass (shallower sun angle), and are scaled
    down together, preserving their ratio, whenever their sum would exceed 1
    — otherwise the ground-level irradiance
    (`toa_irradiance * (1 - reflection - absorption)`) could go negative,
    which is not physical.

    Args:
        theta: Sun angle in radians.
        base_reflection: Reflection fraction at zenith (sun straight up).
        base_absorption: Absorption fraction at zenith (sun straight up).
        min_sin_elevation: Lower clamp used in the air-mass factor.

    Returns:
        Tuple of `(reflection_coefficient, absorption_coefficient)`, each in
        [0, 1] and summing to at most 1.
    """
    airmass = compute_airmass_factor(theta, min_sin_elevation)
    reflection = np.clip(base_reflection * airmass, 0.0, None)
    absorption = np.clip(base_absorption * airmass, 0.0, None)
    total = reflection + absorption
    scale = np.where(total > 1.0, 1.0 / total, 1.0)
    return reflection * scale, absorption * scale


def compute_ground_level_irradiance(
    toa_irradiance: float, reflection_coefficient: float, absorption_coefficient: float
) -> float:
    """Compute the shortwave irradiance that reaches the ground surface.

    Args:
        toa_irradiance: Irradiance above the local atmosphere column, W/m^2.
        reflection_coefficient: Fraction reflected away by the atmosphere.
        absorption_coefficient: Fraction absorbed by the atmosphere.

    Returns:
        Irradiance reaching the ground, W/m^2.
    """
    return toa_irradiance * (1.0 - reflection_coefficient - absorption_coefficient)


def compute_atmosphere_absorbed_shortwave(
    toa_irradiance: float, absorption_coefficient: float
) -> float:
    """Compute the shortwave flux absorbed directly by the atmosphere.

    Args:
        toa_irradiance: Irradiance above the local atmosphere column, W/m^2.
        absorption_coefficient: Fraction absorbed by the atmosphere.

    Returns:
        Absorbed shortwave flux, W/m^2.
    """
    return toa_irradiance * absorption_coefficient


def compute_atmosphere_absorbed_longwave(
    ground_reflected_shortwave: float,
    ground_emitted_longwave: float,
    longwave_absorption_coefficient: float,
) -> float:
    """Compute the flux absorbed by the atmosphere from the ground side.

    Args:
        ground_reflected_shortwave: Shortwave flux reflected by the ground,
            W/m^2.
        ground_emitted_longwave: Longwave flux emitted by the ground, W/m^2.
        longwave_absorption_coefficient: Fixed fraction of ground-side flux
            absorbed by the atmosphere.

    Returns:
        Absorbed flux, W/m^2.
    """
    return longwave_absorption_coefficient * (
        ground_reflected_shortwave + ground_emitted_longwave
    )


def compute_convective_flux(
    temperature_ground: float,
    temperature_atmosphere: float,
    convection_coefficient: float,
) -> float:
    """Compute the convective/conductive flux from the ground to the atmosphere.

    Args:
        temperature_ground: Ground temperature, K.
        temperature_atmosphere: Atmosphere temperature, K.
        convection_coefficient: Convective heat transfer coefficient, W/m^2/K.

    Returns:
        Flux leaving the ground toward the atmosphere, W/m^2 (negative when
        the atmosphere is warmer than the ground).
    """
    return convection_coefficient * (temperature_ground - temperature_atmosphere)


def compute_atmosphere_cooling_flux(
    temperature_atmosphere: float,
    deep_atmosphere_temperature: float,
    cooling_coefficient: float,
) -> float:
    """Compute the atmosphere's heat loss to deeper layers and space.

    Args:
        temperature_atmosphere: Atmosphere temperature, K.
        deep_atmosphere_temperature: Reference deep-atmosphere temperature, K.
        cooling_coefficient: Cooling rate coefficient, W/m^2/K.

    Returns:
        Cooling flux leaving the atmosphere, W/m^2.
    """
    return cooling_coefficient * (temperature_atmosphere - deep_atmosphere_temperature)


def compute_atmosphere_back_radiation(
    temperature_atmosphere: float,
    emissivity: float,
    longwave_absorption_coefficient: float,
) -> float:
    """Compute the longwave flux the atmosphere radiates back to the ground.

    Args:
        temperature_atmosphere: Atmosphere temperature, K.
        emissivity: Atmosphere longwave emissivity, 0-1.
        longwave_absorption_coefficient: Fraction of ground-side flux the
            atmosphere absorbs (reused here to scale how much of the
            atmosphere's emission is directed back down, i.e. the
            greenhouse coupling strength).

    Returns:
        Back-radiation flux received by the ground, W/m^2.
    """
    return (
        longwave_absorption_coefficient
        * emissivity
        * STEFAN_BOLTZMANN
        * temperature_atmosphere**4
    )


def compute_atmosphere_temperature_rate(
    absorbed_shortwave: float,
    absorbed_longwave: float,
    convective_flux: float,
    cooling_flux: float,
    heat_capacity: float,
) -> float:
    """Compute the atmosphere temperature rate of change from its energy balance.

    Args:
        absorbed_shortwave: Shortwave flux absorbed directly by the
            atmosphere, W/m^2.
        absorbed_longwave: Flux absorbed by the atmosphere from the ground
            side (reflected shortwave + emitted longwave), W/m^2.
        convective_flux: Convective/conductive flux received from the
            ground, W/m^2.
        cooling_flux: Flux lost to deeper atmosphere layers and space, W/m^2.
        heat_capacity: Areal heat capacity of the atmosphere layer, J/m^2/K.

    Returns:
        Rate of change of atmosphere temperature, K/s.
    """
    net_flux = absorbed_shortwave + absorbed_longwave + convective_flux - cooling_flux
    return net_flux / heat_capacity
