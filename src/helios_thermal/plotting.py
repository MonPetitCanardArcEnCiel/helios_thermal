from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from helios_thermal.simulation import SimulationResult


def plot_results(
    result: SimulationResult, output_dir: str, atmosphere_enabled: bool, ground_name: str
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

    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    fig.suptitle(f"Ground type: {ground_name}")

    axes[0].plot(result.time_hours, result.toa_irradiance, label="Top-of-atmosphere irradiance")
    if atmosphere_enabled:
        axes[0].plot(result.time_hours, result.surface_irradiance, label="Surface irradiance (post-atmosphere)")
    axes[0].set_ylabel("Irradiance (W/m^2)")
    axes[0].set_title("Solar irradiance")
    axes[0].legend()

    axes[1].plot(result.time_hours, result.ground_temperature, label="Ground temperature")
    if atmosphere_enabled and result.atmosphere_temperature is not None:
        axes[1].plot(result.time_hours, result.atmosphere_temperature, label="Atmosphere temperature")
    axes[1].set_ylabel("Temperature (K)")
    axes[1].set_xlabel("Time (hours)")
    axes[1].set_title("Temperature evolution")
    axes[1].legend()

    fig.tight_layout()
    figure_path = output_path / "simulation_results.png"
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    return figure_path
