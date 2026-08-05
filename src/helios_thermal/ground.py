from __future__ import annotations

from helios_thermal.constants import STEFAN_BOLTZMANN


def compute_ground_absorbed_shortwave(irradiance: float, albedo: float) -> float:
    """Compute the shortwave flux absorbed by the ground (not reflected).

    Args:
        irradiance: Solar irradiance reaching the ground surface, W/m^2.
        albedo: Fraction of irradiance reflected away, 0-1.

    Returns:
        Absorbed shortwave flux, W/m^2.
    """
    return (1.0 - albedo) * irradiance


def compute_ground_emitted_longwave(temperature: float, emissivity: float) -> float:
    """Compute the ground's blackbody longwave emission.

    Args:
        temperature: Ground temperature, K.
        emissivity: Ground longwave emissivity, 0-1.

    Returns:
        Emitted longwave flux, W/m^2.
    """
    return emissivity * STEFAN_BOLTZMANN * temperature**4


def compute_ground_temperature_rate(
    temperature: float,
    irradiance: float,
    albedo: float,
    emissivity: float,
    heat_capacity: float,
    convection_flux: float = 0.0,
    back_radiation: float = 0.0,
) -> float:
    """Compute the ground temperature rate of change from its energy balance.

    Args:
        temperature: Current ground temperature, K.
        irradiance: Solar irradiance reaching the ground surface, W/m^2.
        albedo: Fraction of irradiance reflected away, 0-1.
        emissivity: Ground longwave emissivity, 0-1.
        heat_capacity: Areal heat capacity of the ground layer, J/m^2/K.
        convection_flux: Net convective/conductive flux leaving the ground
            toward the atmosphere, W/m^2 (0 when the atmosphere phase is
            disabled).
        back_radiation: Longwave flux received back from the atmosphere,
            W/m^2 (0 when the atmosphere phase is disabled).

    Returns:
        Rate of change of ground temperature, K/s.
    """
    absorbed = compute_ground_absorbed_shortwave(irradiance, albedo)
    emitted = compute_ground_emitted_longwave(temperature, emissivity)
    net_flux = absorbed - emitted - convection_flux + back_radiation
    return net_flux / heat_capacity
