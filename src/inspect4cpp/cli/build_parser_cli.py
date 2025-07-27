"""
build_parse_cli.py

Command-line interface for extracting build system metadata from a C++ project
(or multiple sub-projects) by detecting CMakeLists.txt or Makefile files.

This tool scans the given directory (recursively) for any CMake or Makefile
roots, parses each found project, and aggregates the metadata.

Features:
- Recursively walk DIRECTORY and detect folders with CMakeLists.txt or Makefile.
- Parse each sub-project via parse_cmake_project or parse_makefile_project.
- Aggregate results into a mapping: relative_path → metadata.
- Export combined results in JSON and/or HTML, or pretty-print to console.

Usage:
    # Pretty-print all discovered projects to console
    python -m inspect4cpp.cli.build_parse_cli myproject/ --pretty

    # Save aggregated JSON and HTML to default 'outputs/' directory
    python -m inspect4cpp.cli.build_parse_cli myproject/ --output-json --output-html

    # Save to custom folder 'reports'
    python -m inspect4cpp.cli.build_parse_cli myproject/ \
        --output-json --output-html --out-dir=reports
"""

import os
import json
import click

from inspect4cpp.analyzers.build_parser import (
    parse_cmake_project,
    parse_makefile_project,
)
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(
    help="""
Extract build system metadata from a C++ project directory and any subdirectories
containing CMakeLists.txt or Makefile. Results are aggregated by relative path.
"""
)
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="PROJECT_DIR",
)
@click.option(
    "--output-json",
    is_flag=True,
    help="Save JSON report to the output directory.",
)
@click.option(
    "--output-html",
    is_flag=True,
    help="Save HTML report (generated from JSON) to the output directory.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON result to stdout or file with indentation.",
)
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Folder to write JSON/HTML outputs when file flags are used.",
)
def cli(path, output_json, output_html, pretty, out_dir):
    """
    1) Walk PROJECT_DIR recursively to find any subdirectory containing CMakeLists.txt or Makefile.
    2) For each such directory, detect its build system and parse metadata.
    3) Aggregate results keyed by each subdirectory's relative path.
    4) Export aggregated report in JSON and/or HTML, or pretty-print to console.
    """
    click.echo(f"[INFO] Scanning for build projects under: {path}")

    aggregated: dict[str, dict] = {}
    for root, dirs, files in os.walk(path):
        rel = os.path.relpath(root, start=path)
        # skip the '.' entry if root == path
        if "CMakeLists.txt" in files:
            click.echo(f"[INFO] Detected CMake project at: {root}")
            try:
                aggregated[rel] = parse_cmake_project(root)
            except Exception as e:
                click.secho(
                    f"[WARNING] Failed to parse CMake at {root}: {e}", fg="yellow"
                )
        elif "Makefile" in files:
            click.echo(f"[INFO] Detected Makefile project at: {root}")
            try:
                aggregated[rel] = parse_makefile_project(root)
            except Exception as e:
                click.secho(
                    f"[WARNING] Failed to parse Makefile at {root}: {e}", fg="yellow"
                )

    if not aggregated:
        click.secho(
            "[ERROR] No CMakeLists.txt or Makefile found anywhere under the given path.",
            fg="red",
        )
        raise click.Abort()

    # Prepare output directory if writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # JSON report handling
    if output_json:
        json_path = os.path.join(out_dir, "build.json")
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(aggregated, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # HTML report handling (converts JSON to HTML)
    if output_html:
        html_path = os.path.join(out_dir, "build.html")
        json_output_to_html(aggregated, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # Console output: pretty-print or minimal
    if pretty or (not output_json and not output_html):
        click.echo(
            json.dumps(aggregated, indent=2 if pretty else None, ensure_ascii=False)
        )


if __name__ == "__main__":
    cli()
