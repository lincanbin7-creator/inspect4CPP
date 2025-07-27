"""
build_parser_cli.py

Command-line interface for extracting build system metadata from a C++ project.

This CLI tool detects whether a project uses CMake (via CMakeLists.txt) or Makefile,
then parses the corresponding configuration to extract build metadata including:

- Compiler invocation commands
- Source file listings
- Include directory paths
- Defined compiler macros
- Build targets and dependencies

It supports exporting the results in JSON and/or HTML formats, and
allows pretty-printed console output for quick inspection.

Usage:
    # Pretty-print JSON to console
    python -m inspect4cpp.cli.build_parse_cli myproject/ --pretty

    # Save JSON and HTML to default 'outputs/' directory
    python -m inspect4cpp.cli.build_parse_cli myproject/ --output-json --output-html

    # Save JSON and HTML to custom folder 'reports'
    python -m inspect4cpp.cli.build_parse_cli myproject/ \
        --output-json --output-html --out-dir=reports

Options:
    PROJECT_DIR        Path to a directory containing CMakeLists.txt or Makefile
    --output-json      Flag to write JSON report to the output directory
    --output-html      Flag to write HTML report (from JSON) to the output directory
    --pretty           Flag to pretty-print JSON (console or file) with indentation
    --out-dir PATH     Directory where JSON/HTML outputs will be saved (default 'outputs')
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
    Extract build system metadata from a C++ project using CMake or Makefile.

    The tool will detect which build system is present in the given directory,
    parse it accordingly, and output structured metadata about the project's
    build configuration.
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
    Main entry point for the build parser CLI.

    1. Detects whether the project uses CMake or Makefile.
    2. Parses the appropriate build configuration.
    3. Outputs metadata in JSON and/or HTML formats, or prints to console.
    """
    # 1) Detect build system based on presence of configuration files
    cmake_path = os.path.join(path, "CMakeLists.txt")
    makefile_path = os.path.join(path, "Makefile")

    if os.path.isfile(cmake_path):
        click.echo(f"[INFO] Detected CMake project: {path}")
        result = parse_cmake_project(path)
    elif os.path.isfile(makefile_path):
        click.echo(f"[INFO] Detected Makefile project: {path}")
        result = parse_makefile_project(path)
    else:
        # Exit early if no supported build file is found
        click.secho(
            "[ERROR] No CMakeLists.txt or Makefile found in the given path.",
            fg="red",
        )
        raise click.Abort()

    # 2) Prepare output directory when writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 3) Handle JSON output: write to file if requested
    if output_json:
        json_path = os.path.join(out_dir, "build.json")
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(result, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 4) Handle HTML output: generate from JSON and write to file
    if output_html:
        html_path = os.path.join(out_dir, "build.html")
        json_output_to_html(result, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 5) Console output: print JSON when no files are written or when --pretty is set
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
