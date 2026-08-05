from __future__ import annotations

import argparse

from helios_thermal.config import load_config
from helios_thermal.plotting import plot_results
from helios_thermal.simulation import run_simulation


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for the simulation CLI.

    Args:
        argv: Argument list, or None to use `sys.argv`.

    Returns:
        Parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description="Ground/atmosphere day-night thermal simulation."
    )
    parser.add_argument(
        "--config", default="configs/default.yaml", help="Path to YAML config file."
    )
    parser.add_argument(
        "--days",
        type=int,
        default=None,
        help="Override number of days simulated.",
    )
    parser.add_argument(
        "--no-atmosphere",
        action="store_true",
        help="Force-disable the atmosphere phase (phase 2).",
    )
    parser.add_argument(
        "--no-season",
        action="store_true",
        help="Force-disable the seasonal cycle phase (phase 3).",
    )
    parser.add_argument(
        "--output-dir", default=None, help="Override the plot output directory."
    )
    parser.add_argument(
        "--show",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Override config.plot.show (--show / --no-show).",
    )
    parser.add_argument(
        "--save",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Override config.plot.save (--save / --no-save).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """Run the simulation from the command line and save result plots.

    Args:
        argv: Argument list, or None to use `sys.argv`.
    """
    args = parse_args(argv)
    config = load_config(args.config)

    if args.no_atmosphere:
        config.atmosphere.enabled = False
    if args.no_season:
        config.season.enabled = False
    if args.days is not None:
        config.num_days = args.days
    if args.output_dir is not None:
        config.plot.output_dir = args.output_dir
    if args.show is not None:
        config.plot.show = args.show
    if args.save is not None:
        config.plot.save = args.save

    result = run_simulation(config)
    figure_path = plot_results(
        result, config.atmosphere.enabled, config.ground.name, config.plot
    )
    if figure_path is not None:
        print(f"Simulation complete. Plot saved to {figure_path}")
    else:
        print("Simulation complete. No plot saved.")


if __name__ == "__main__":
    main()
