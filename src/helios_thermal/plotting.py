from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.ticker import MultipleLocator

from helios_thermal.config import PlotConfig
from helios_thermal.simulation import SimulationResult

SHORT_RUN_MAX_HOURS = 24.0 * 10.0
"""Runs at or below this span keep the full hourly-resolution plot. Longer
runs switch to a daily-aggregated view to stay readable."""

LONG_RUN_MONTH_THRESHOLD_DAYS = 90.0
"""Above this many simulated days, x-axis ticks switch from weekly to
monthly spacing."""


def aggregate_daily(
    time_hours: np.ndarray, values: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Aggregate a time series into per-simulated-day min/mean/max.

    Args:
        time_hours: Elapsed simulation time, hours since start (sorted).
        values: Series to aggregate, same shape as `time_hours`.

    Returns:
        Tuple of `(day_centers, day_min, day_mean, day_max)`, one entry per
        simulated day. `day_centers` is in days since start (e.g. 0.5 for
        the first day).
    """
    total_hours = time_hours[-1] if time_hours.size else 0.0
    num_days = max(int(np.ceil(total_hours / 24.0)), 1)
    day_edges = np.arange(num_days + 1) * 24.0
    edge_indices = np.searchsorted(time_hours, day_edges)

    day_min = np.empty(num_days)
    day_mean = np.empty(num_days)
    day_max = np.empty(num_days)
    for day in range(num_days):
        start, end = edge_indices[day], edge_indices[day + 1]
        end = max(end, start + 1)
        segment = values[start:end]
        day_min[day] = segment.min()
        day_mean[day] = segment.mean()
        day_max[day] = segment.max()

    day_centers = np.arange(num_days) + 0.5
    return day_centers, day_min, day_mean, day_max


def plot_short_run(
    temperature_axis: Axes,
    irradiance_axis: Axes,
    result: SimulationResult,
    atmosphere_enabled: bool,
) -> None:
    """Plot the full hourly-resolution time series (runs up to ~10 days).

    Args:
        temperature_axis: Axes to plot temperature series on.
        irradiance_axis: Twin axes to plot irradiance series on.
        result: Simulation output to plot.
        atmosphere_enabled: Whether to overlay atmosphere-phase series.
    """
    temperature_axis.plot(
        result.time_hours,
        result.ground_temperature,
        color="tab:red",
        label="Ground temperature",
    )
    if atmosphere_enabled and result.atmosphere_temperature is not None:
        temperature_axis.plot(
            result.time_hours,
            result.atmosphere_temperature,
            color="tab:orange",
            label="Atmosphere temperature",
        )
    temperature_axis.set_xlabel("Time (hours)")

    irradiance_axis.plot(
        result.time_hours,
        result.toa_irradiance,
        color="tab:blue",
        linestyle=":",
        label="Top-of-atmosphere irradiance",
    )
    if atmosphere_enabled:
        irradiance_axis.plot(
            result.time_hours,
            result.surface_irradiance,
            color="tab:cyan",
            linestyle=":",
            label="Surface irradiance (post-atmosphere)",
        )

    temperature_axis.xaxis.set_major_locator(MultipleLocator(12))
    temperature_axis.xaxis.set_minor_locator(MultipleLocator(3))


def plot_long_run(
    temperature_axis: Axes,
    irradiance_axis: Axes,
    result: SimulationResult,
    atmosphere_enabled: bool,
) -> None:
    """Plot a daily-aggregated view (min/mean/max), for runs of ~weeks or more.

    Raw hourly series over months/a year become an unreadable solid blob, so
    each simulated day is collapsed to a min/mean/max band for temperature
    and a daily mean for irradiance, plotted against a day-based x-axis.

    Args:
        temperature_axis: Axes to plot temperature series on.
        irradiance_axis: Twin axes to plot irradiance series on.
        result: Simulation output to plot.
        atmosphere_enabled: Whether to overlay atmosphere-phase series.
    """
    ground_days, ground_min, ground_mean, ground_max = aggregate_daily(
        result.time_hours, result.ground_temperature
    )
    temperature_axis.plot(
        ground_days,
        ground_mean,
        color="tab:red",
        label="Ground temperature (daily mean)",
    )
    temperature_axis.fill_between(
        ground_days, ground_min, ground_max, color="tab:red", alpha=0.2
    )

    if atmosphere_enabled and result.atmosphere_temperature is not None:
        atmo_days, atmo_min, atmo_mean, atmo_max = aggregate_daily(
            result.time_hours, result.atmosphere_temperature
        )
        temperature_axis.plot(
            atmo_days,
            atmo_mean,
            color="tab:orange",
            label="Atmosphere temperature (daily mean)",
        )
        temperature_axis.fill_between(
            atmo_days, atmo_min, atmo_max, color="tab:orange", alpha=0.2
        )
    temperature_axis.set_xlabel("Time (days)")

    toa_days, _, toa_mean, _ = aggregate_daily(result.time_hours, result.toa_irradiance)
    irradiance_axis.plot(
        toa_days,
        toa_mean,
        color="tab:blue",
        linestyle=":",
        label="Top-of-atmosphere irradiance (daily mean)",
    )
    if atmosphere_enabled:
        surface_days, _, surface_mean, _ = aggregate_daily(
            result.time_hours, result.surface_irradiance
        )
        irradiance_axis.plot(
            surface_days,
            surface_mean,
            color="tab:cyan",
            linestyle=":",
            label="Surface irradiance (post-atmosphere, daily mean)",
        )

    total_days = ground_days[-1] + 0.5 if ground_days.size else 0.0
    if total_days > LONG_RUN_MONTH_THRESHOLD_DAYS:
        major_step, minor_step = 30.0, 5.0
    else:
        major_step, minor_step = 7.0, 1.0
    temperature_axis.xaxis.set_major_locator(MultipleLocator(major_step))
    temperature_axis.xaxis.set_minor_locator(MultipleLocator(minor_step))


def compute_figure_filename(plot_config: PlotConfig, ground_name: str) -> str:
    """Compute the figure file name from the plot config and ground name.

    Args:
        plot_config: Plot configuration (base name, extension, suffix).
        ground_name: Display name of the ground type.

    Returns:
        File name, e.g. `"simulation_results_Soil.png"` or, with a suffix,
        `"simulation_results_Soil_dry.png"`.
    """
    stem = f"{plot_config.base_name}_{ground_name}"
    if plot_config.suffix:
        stem = f"{stem}_{plot_config.suffix}"
    return f"{stem}.{plot_config.extension}"


def plot_results(
    result: SimulationResult,
    atmosphere_enabled: bool,
    ground_name: str,
    plot_config: PlotConfig,
) -> Path | None:
    """Plot irradiance and temperature time series, showing and/or saving it.

    Runs spanning up to ~10 days use the full hourly-resolution series.
    Longer runs (weeks to a year) switch to a daily min/mean/max aggregation
    with a day-based x-axis, so seasonal-scale runs stay readable instead of
    collapsing into a solid oscillating blob.

    Args:
        result: Simulation output to plot.
        atmosphere_enabled: Whether to overlay atmosphere-phase series
            (surface irradiance post-atmosphere, atmosphere temperature).
        ground_name: Display name of the ground type, shown in the figure
            title and (by default) the file name.
        plot_config: Controls whether the figure is shown and/or saved, and
            the saved file's name/location.

    Returns:
        Path to the saved figure, or None if `plot_config.save` is False.
    """
    fig, temperature_axis = plt.subplots(figsize=(10, 6))
    fig.suptitle(f"Ground type: {ground_name}")
    irradiance_axis = temperature_axis.twinx()

    total_hours = result.time_hours[-1] if result.time_hours.size else 0.0
    if total_hours > SHORT_RUN_MAX_HOURS:
        plot_long_run(temperature_axis, irradiance_axis, result, atmosphere_enabled)
    else:
        plot_short_run(temperature_axis, irradiance_axis, result, atmosphere_enabled)

    temperature_axis.set_ylabel("Temperature (K)")
    irradiance_axis.set_ylabel("Irradiance (W/m^2)")

    temperature_axis.grid(which="major", axis="x", linestyle="-", alpha=0.6)
    temperature_axis.grid(which="minor", axis="x", linestyle=":", alpha=0.3)
    temperature_axis.grid(which="major", axis="y", linestyle="-", alpha=0.6)

    temperature_handles, temperature_labels = (
        temperature_axis.get_legend_handles_labels()
    )
    irradiance_handles, irradiance_labels = irradiance_axis.get_legend_handles_labels()
    temperature_axis.legend(
        temperature_handles + irradiance_handles,
        temperature_labels + irradiance_labels,
        loc="best",
    )

    fig.tight_layout()

    figure_path = None
    if plot_config.save:
        output_path = Path(plot_config.output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        figure_path = output_path / compute_figure_filename(plot_config, ground_name)
        fig.savefig(figure_path, dpi=150)

    if plot_config.show:
        plt.show()

    plt.close(fig)
    return figure_path
