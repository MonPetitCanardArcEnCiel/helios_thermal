from __future__ import annotations

from pathlib import Path

from helios_thermal.config import load_config
from helios_thermal.config import load_ground_config


def test_load_config_reads_ground_params_from_referenced_file(tmp_path: Path) -> None:
    ground_dir = tmp_path / "ground"
    ground_dir.mkdir()
    ground_file = ground_dir / "custom.yaml"
    ground_file.write_text(
        "albedo: 0.42\nemissivity: 0.8\nheat_capacity: 123456.0\ninitial_temperature: 275.0\n"
    )

    main_file = tmp_path / "main.yaml"
    main_file.write_text("ground_config: ground/custom.yaml\n")

    config = load_config(main_file)

    assert config.ground.albedo == 0.42
    assert config.ground.emissivity == 0.8
    assert config.ground.heat_capacity == 123456.0
    assert config.ground.initial_temperature == 275.0


def test_load_config_defaults_to_soil_ground_config(tmp_path: Path) -> None:
    ground_dir = tmp_path / "ground"
    ground_dir.mkdir()
    (ground_dir / "soil.yaml").write_text("albedo: 0.3\n")

    main_file = tmp_path / "main.yaml"
    main_file.write_text("solar:\n  peak_irradiance: 900.0\n")

    config = load_config(main_file)

    assert config.ground.albedo == 0.3
    assert config.solar.peak_irradiance == 900.0


def test_load_config_reads_num_days_from_simulation_section(tmp_path: Path) -> None:
    ground_dir = tmp_path / "ground"
    ground_dir.mkdir()
    (ground_dir / "soil.yaml").write_text("albedo: 0.3\n")

    main_file = tmp_path / "main.yaml"
    main_file.write_text("simulation:\n  num_days: 5\n")

    config = load_config(main_file)

    assert config.num_days == 5


def test_load_ground_config_defaults_name_to_file_stem(tmp_path: Path) -> None:
    ground_file = tmp_path / "sea_ice.yaml"
    ground_file.write_text("albedo: 0.6\n")

    ground = load_ground_config(ground_file)

    assert ground.name == "Sea Ice"


def test_load_ground_config_uses_explicit_name_when_set(tmp_path: Path) -> None:
    ground_file = tmp_path / "sea_ice.yaml"
    ground_file.write_text("albedo: 0.6\nname: Custom Ice\n")

    ground = load_ground_config(ground_file)

    assert ground.name == "Custom Ice"
