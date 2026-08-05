from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class SolarConfig:
    """Parameters describing the incoming solar radiation."""

    peak_irradiance: float = 1000.0
    """Clear-sky peak surface irradiance at solar noon, W/m^2."""

    toa_irradiance: float = 1361.0
    """Top-of-atmosphere solar constant, W/m^2 (used for reference plots)."""


@dataclass
class GroundConfig:
    """Parameters describing the ground thermal behavior."""

    albedo: float = 0.3
    """Fraction of incoming shortwave radiation reflected by the ground."""

    emissivity: float = 0.95
    """Ground longwave (blackbody) emissivity."""

    heat_capacity: float = 3.6e5
    """Areal heat capacity of the ground active layer, J/m^2/K (~0.3 m soil
    depth, density 1500 kg/m^3, specific heat 800 J/kg/K)."""

    initial_temperature: float = 288.0
    """Initial ground temperature, K."""

    name: str | None = None
    """Display name of the ground type, used in plot titles. Defaults to
    the ground config file's stem (e.g. `sea_ice.yaml` -> "Sea Ice") when
    not set explicitly."""


@dataclass
class AtmosphereConfig:
    """Parameters describing the near-surface atmosphere layer (phase 2)."""

    enabled: bool = False
    """Whether the atmosphere phase is active."""

    reflection_coefficient: float = 0.06
    """Baseline (zenith-sun) fraction of incoming shortwave reflected away
    by the atmosphere before reaching the ground."""

    shortwave_absorption_coefficient: float = 0.10
    """Baseline (zenith-sun) fraction of incoming shortwave absorbed by the
    atmosphere before reaching the ground."""

    longwave_absorption_coefficient: float = 0.8
    """Fixed fraction of the ground's reflected shortwave and emitted
    longwave radiation absorbed by the atmosphere."""

    emissivity: float = 0.8
    """Atmosphere longwave emissivity, used for back-radiation to ground."""

    heat_capacity: float = 6.0e5
    """Areal heat capacity of the near-surface atmosphere layer, J/m^2/K
    (~500 m well-mixed boundary layer depth, density 1.2 kg/m^3, specific
    heat 1005 J/kg/K)."""

    convection_coefficient: float = 5.0
    """Ground-atmosphere convective heat transfer coefficient, W/m^2/K."""

    cooling_coefficient: float = 8.0
    """Rate coefficient for atmosphere heat loss to deeper/upper layers and
    space, W/m^2/K."""

    deep_atmosphere_temperature: float = 250.0
    """Reference temperature of the deeper atmosphere the near-surface
    layer relaxes toward, K."""

    initial_temperature: float = 280.0
    """Initial atmosphere temperature, K."""

    min_sin_elevation: float = 0.05
    """Lower clamp on sin(elevation) used when computing the atmospheric
    air-mass factor, to avoid division blow-up near the horizon."""


@dataclass
class SeasonConfig:
    """Parameters describing the seasonal cycle (phase 3)."""

    enabled: bool = False
    """Whether the seasonal cycle phase is active."""

    latitude_deg: float = 45.0
    """Site latitude, degrees (positive = northern hemisphere)."""

    start_day_of_year: int = 172
    """Day of year (1-365) simulation starts on."""


@dataclass
class PlotConfig:
    """Parameters controlling how the result plot is displayed and saved."""

    show: bool = False
    """Whether to display the figure interactively."""

    save: bool = True
    """Whether to save the figure to disk."""

    base_name: str = "simulation_results"
    """Base name for the saved figure file."""

    extension: str = "png"
    """File extension (without leading dot) for the saved figure."""

    output_dir: str = "output"
    """Directory the figure is saved into."""

    suffix: str | None = None
    """Optional suffix appended to the figure file name, after the ground
    name."""


@dataclass
class SimulationConfig:
    """Top-level simulation configuration bundling all phases."""

    solar: SolarConfig = field(default_factory=SolarConfig)
    ground: GroundConfig = field(default_factory=GroundConfig)
    atmosphere: AtmosphereConfig = field(default_factory=AtmosphereConfig)
    season: SeasonConfig = field(default_factory=SeasonConfig)
    plot: PlotConfig = field(default_factory=PlotConfig)

    num_days: int = 1
    """Number of consecutive days to simulate. Independent of the season
    phase: with season disabled, each day repeats the same fixed-length
    diurnal cycle."""

    time_step_seconds: float = 300.0
    """Output sampling time step, seconds."""


def load_ground_config(path: str | Path) -> GroundConfig:
    """Load a ground configuration from a standalone YAML file.

    Args:
        path: Path to the YAML ground config file.

    Returns:
        Populated ground configuration.
    """
    ground_path = Path(path)
    with ground_path.open(encoding="utf-8") as ground_config_file:
        raw = yaml.safe_load(ground_config_file) or {}
    raw.setdefault("name", ground_path.stem.replace("_", " ").title())
    return GroundConfig(**raw)


def load_config(path: str | Path) -> SimulationConfig:
    """Load a simulation configuration from a YAML file.

    Missing sections or fields fall back to the dataclass defaults, so a
    config file only needs to specify the parameters it wants to override.
    Ground parameters are loaded from a separate file referenced by the
    `ground_config` key (a path resolved relative to this file's directory),
    so ground presets (soil, grass, asphalt, sea ice, ...) can be swapped
    without touching the rest of the config.

    Args:
        path: Path to the YAML config file.

    Returns:
        Populated simulation configuration.
    """
    config_path = Path(path)
    with config_path.open(encoding="utf-8") as config_file:
        raw = yaml.safe_load(config_file) or {}

    ground_config_path = config_path.parent / raw.get(
        "ground_config", "ground/soil.yaml"
    )

    simulation_section = raw.get("simulation", {})
    return SimulationConfig(
        solar=SolarConfig(**raw.get("solar", {})),
        ground=load_ground_config(ground_config_path),
        atmosphere=AtmosphereConfig(**raw.get("atmosphere", {})),
        season=SeasonConfig(**raw.get("season", {})),
        plot=PlotConfig(**raw.get("plot", {})),
        num_days=simulation_section.get("num_days", 1),
        time_step_seconds=simulation_section.get("time_step_seconds", 300.0),
    )
