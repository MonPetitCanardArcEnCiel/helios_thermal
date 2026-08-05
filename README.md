# helios_thermal

A small physics simulation of ground and air heating over a day/night cycle,
driven by solar radiation. Built in three toggleable phases:

1. **Sun + ground** — the ground absorbs shortwave solar radiation (minus
   albedo) and cools by blackbody (longwave) emission. Solar radiation is 0
   at night.
2. **+ Atmosphere** — a uniform-temperature near-surface atmosphere layer
   reflects and absorbs part of the incoming sunlight (more at shallow sun
   angles), absorbs part of the ground's reflected/emitted energy
   (greenhouse effect), exchanges heat with the ground via
   convection/conduction, and loses heat to the wider atmosphere/space.
3. **+ Seasonal cycle** — day length and the sun's peak elevation vary with
   latitude and day-of-year across a multi-day run.

All physical parameters (albedo, emissivity, heat capacities, convection and
absorption coefficients, latitude, etc.) are adjustable through a YAML config
file. Phases 2 and 3 are independently toggled on/off.

## Install

```bash
uv venv
uv pip install -e ".[dev]"
```

## Usage

Run with the default config (phase 1 only — ground heating under the sun,
atmosphere and season disabled):

```bash
uv run python -m helios_thermal.cli --config configs/default.yaml
```

This writes a plot (irradiance + temperature vs. hour of day) to
`output/simulation_results_Soil.png` (see [Plot output](#plot-output) below).

### Enable the atmosphere phase

Set `atmosphere.enabled: true` in your config, or force it from the CLI:

```bash
uv run python -m helios_thermal.cli --config configs/default.yaml \
  --output-dir output/with_atmosphere
```

(edit `configs/default.yaml` first and flip `atmosphere.enabled` to `true`,
or copy it to a new file and edit that copy).

### Run multiple days

`simulation.num_days` controls how many days are simulated and works with
any combination of phases — with the season phase off, each day just repeats
the same fixed-length diurnal cycle (handy for watching the temperature
settle from its initial condition):

```bash
uv run python -m helios_thermal.cli --config configs/default.yaml --days 5
```

### Enable the seasonal cycle

Set `season.enabled: true`, plus `season.latitude_deg` and
`season.start_day_of_year`, and use `simulation.num_days` (or `--days`) for
a multi-day run:

```yaml
season:
  enabled: true
  latitude_deg: 55.0
  start_day_of_year: 355   # e.g. near winter solstice

simulation:
  num_days: 5
```

```bash
uv run python -m helios_thermal.cli --config configs/my_winter_run.yaml
```

### Switch ground type

Ground parameters (albedo, emissivity, heat capacity, initial temperature)
live in their own file under [configs/ground/](configs/ground/), referenced
from the main config via `ground_config`. Presets included:

- [soil.yaml](configs/ground/soil.yaml) — bare/dry soil (default)
- [grass.yaml](configs/ground/grass.yaml) — vegetated, moist soil
- [asphalt.yaml](configs/ground/asphalt.yaml) — dark paved surface
- [sea_ice.yaml](configs/ground/sea_ice.yaml) — bare sea ice, polar setting

```yaml
ground_config: ground/asphalt.yaml
```

Add your own by dropping a new YAML file in `configs/ground/` with the same
four fields and pointing `ground_config` at it.

### Plot output

The `plot` section controls whether the figure is shown, saved, and its file
name/location:

```yaml
plot:
  show: false                # display the figure interactively
  save: true                 # save the figure to disk
  base_name: simulation_results
  extension: png
  output_dir: output
  suffix: null                # optional, e.g. "dry_run"
```

The saved file is named `{base_name}_{ground_name}.{extension}`, or
`{base_name}_{ground_name}_{suffix}.{extension}` when `suffix` is set — e.g.
`simulation_results_Soil.png`, or `run_Asphalt_dry.svg` with
`base_name: run`, `extension: svg`, `suffix: dry` and the asphalt ground
preset.

### CLI flags

```
--config PATH        Path to YAML config file (default: configs/default.yaml)
--days N             Override number of simulated days
--no-atmosphere      Force-disable the atmosphere phase regardless of config
--no-season          Force-disable the seasonal cycle phase regardless of config
--output-dir DIR     Override the plot output directory
```

## Config reference

See [configs/default.yaml](configs/default.yaml) for every adjustable
parameter and its default value (with the physical reasoning in comments),
and [configs/ground/](configs/ground/) for ground-type presets. Any field
you omit from your own config file falls back to the default defined in
[src/helios_thermal/config.py](src/helios_thermal/config.py).

## Tests

```bash
uv run pytest
```
