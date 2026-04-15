"""Tests for the Click CLI (build and schema commands)."""

import json
from pathlib import Path
from typing import Any

import yaml
from click.testing import CliRunner

from tex_config.cli import main


def _minimal_config() -> dict[str, Any]:
    return {"keyboard": "shinobi", "layout": "ansi"}


def _remap_config() -> dict[str, Any]:
    return {
        "keyboard": "shinobi",
        "layout": "ansi",
        "profiles": {
            1: {
                "layers": {
                    "normal": {
                        "capslock": "left_control",
                    },
                },
            },
        },
    }


class TestSchemaCommand:
    def test_schema_command_writes_json(self, tmp_path: Path) -> None:
        out = tmp_path / "schema.json"
        runner = CliRunner()
        result = runner.invoke(main, ["schema", "--output", str(out)])

        assert result.exit_code == 0, result.output
        data = json.loads(out.read_text())
        assert data["type"] == "object"
        assert "keyboard" in data["properties"]


class TestBuildCommand:
    def test_build_command_produces_tex_file(
        self, tmp_path: Path
    ) -> None:
        cfg_path = tmp_path / "config.yaml"
        cfg_path.write_text(yaml.dump(_minimal_config()))
        out_path = tmp_path / "output.tex"

        runner = CliRunner()
        result = runner.invoke(
            main,
            ["build", "--input", str(cfg_path), "--output", str(out_path)],
        )

        assert result.exit_code == 0, result.output
        data = out_path.read_bytes()
        assert data[:4] == b"CYFI"

    def test_build_command_invalid_config(
        self, tmp_path: Path
    ) -> None:
        cfg_path = tmp_path / "bad.yaml"
        bad_cfg = {"keyboard": "nonexistent_board", "layout": "ansi"}
        cfg_path.write_text(yaml.dump(bad_cfg))
        out_path = tmp_path / "output.tex"

        runner = CliRunner()
        result = runner.invoke(
            main,
            ["build", "--input", str(cfg_path), "--output", str(out_path)],
        )

        assert result.exit_code != 0

    def test_build_command_missing_input(
        self, tmp_path: Path
    ) -> None:
        out_path = tmp_path / "output.tex"

        runner = CliRunner()
        missing = str(tmp_path / "missing.yaml")
        result = runner.invoke(
            main,
            ["build", "--input", missing, "--output", str(out_path)],
        )

        assert result.exit_code != 0

    def test_build_with_remaps(self, tmp_path: Path) -> None:
        cfg_path = tmp_path / "remap.yaml"
        cfg_path.write_text(yaml.dump(_remap_config()))
        out_path = tmp_path / "output.tex"

        runner = CliRunner()
        result = runner.invoke(
            main,
            ["build", "--input", str(cfg_path), "--output", str(out_path)],
        )

        assert result.exit_code == 0, result.output
        data = out_path.read_bytes()
        assert data[:4] == b"CYFI"
        assert len(data) > 64
