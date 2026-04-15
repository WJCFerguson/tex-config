"""Click CLI for tex-config: build and schema commands."""

import json
import sys
from pathlib import Path

import click
import yaml
from pydantic import ValidationError

from tex_config.binary import encode
from tex_config.models import Config
from tex_config.resolver import resolve


@click.group()
def main() -> None:
    """TEX keyboard configuration tool."""


@main.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True),
    help="YAML/JSON config file",
)
@click.option(
    "--output",
    "output_path",
    required=True,
    type=click.Path(),
    help="Output .TEX file path",
)
def build(input_path: str, output_path: str) -> None:
    """Build a .TEX binary from a config file."""
    try:
        raw = Path(input_path).read_text()
        data = yaml.safe_load(raw)
        config = Config(**data)
    except ValidationError as e:
        click.echo(f"Config validation error:\n{e}", err=True)
        sys.exit(1)
    except (OSError, yaml.YAMLError) as e:
        click.echo(f"Error reading config: {e}", err=True)
        sys.exit(1)

    try:
        resolved = resolve(config)
        binary = encode(resolved)
    except (KeyError, ValueError) as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    Path(output_path).write_bytes(binary)
    click.echo(f"Written {len(binary)} bytes to {output_path}")


@main.command()
@click.option(
    "--output",
    "output_path",
    required=True,
    type=click.Path(),
    help="Output JSON Schema file path",
)
def schema(output_path: str) -> None:
    """Export JSON Schema for config files."""
    schema_dict = Config.model_json_schema()
    Path(output_path).write_text(json.dumps(schema_dict, indent=2) + "\n")
    click.echo(f"Schema written to {output_path}")
