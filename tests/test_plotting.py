from __future__ import annotations

from helios_thermal.config import PlotConfig
from helios_thermal.plotting import compute_figure_filename


def test_compute_figure_filename_without_suffix() -> None:
    plot_config = PlotConfig(base_name="simulation_results", extension="png")
    assert compute_figure_filename(plot_config, "Soil") == "simulation_results_Soil.png"


def test_compute_figure_filename_with_suffix() -> None:
    plot_config = PlotConfig(base_name="simulation_results", extension="png", suffix="dry")
    assert compute_figure_filename(plot_config, "Soil") == "simulation_results_Soil_dry.png"


def test_compute_figure_filename_uses_custom_base_name_and_extension() -> None:
    plot_config = PlotConfig(base_name="run", extension="svg")
    assert compute_figure_filename(plot_config, "Asphalt") == "run_Asphalt.svg"
