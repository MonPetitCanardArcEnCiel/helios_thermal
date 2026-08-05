from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from helios_thermal.simulation import SimulationResult


def plot_results(
    result: SimulationResult,
    output_dir: str,
    atmosphere_enabled: bool,
    ground_name: str,
) -> Path:
    """Plot irradiance and temperature time series and save them to disk.

    Args:
        result: Simulation output to plot.
        output_dir: Directory the figure is saved into (created if missing).
        atmosphere_enabled: Whether to overlay atmosphere-phase series
            (surface irradiance post-atmosphere, atmosphere temperature).
        ground_name: Display name of the ground type, shown in the figure
            title.

    Returns:
        Path to the saved figure.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    fig, temperature_axis = plt.subplots(figsize=(10, 6))
    fig.suptitle(f"Ground type: {ground_name}")
    irradiance_axis = temperature_axis.twinx()

    temperature_lines = temperature_axis.plot(
        result.time_hours,
        result.ground_temperature,
        color="tab:red",
        label="Ground temperature",
    )
    if atmosphere_enabled and result.atmosphere_temperature is not None:
        temperature_lines += temperature_axis.plot(
            result.time_hours,
            result.atmosphere_temperature,
            color="tab:orange",
            label="Atmosphere temperature",
        )
    temperature_axis.set_xlabel("Time (hours)")
    temperature_axis.set_ylabel("Temperature (K)")

    irradiance_lines = irradiance_axis.plot(
        result.time_hours,
        result.toa_irradiance,
        color="tab:blue",
        linestyle=":",
        label="Top-of-atmosphere irradiance",
    )
    if atmosphere_enabled:
        irradiance_lines += irradiance_axis.plot(
            result.time_hours,
            result.surface_irradiance,
            color="tab:cyan",
            linestyle=":",
            label="Surface irradiance (post-atmosphere)",
        )
    irradiance_axis.set_ylabel("Irradiance (W/m^2)")

    temperature_axis.xaxis.set_major_locator(MultipleLocator(12))
    temperature_axis.xaxis.set_minor_locator(MultipleLocator(3))
    temperature_axis.grid(which="major", axis="x", linestyle="-", alpha=0.6)
    temperature_axis.grid(which="minor", axis="x", linestyle=":", alpha=0.3)
    temperature_axis.grid(which="major", axis="y", linestyle="-", alpha=0.6)

    temperature_axis.legend(
        temperature_lines + irradiance_lines,
        [line.get_label() for line in temperature_lines + irradiance_lines],
        loc="best",
    )

    fig.tight_layout()
    figure_path = output_path / "simulation_results.png"
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    return figure_path
