"""
build_parse_cli.py

Command-line interface for extracting build system metadata from a C++ project.

This CLI tool detects whether a project uses CMake (CMakeLists.txt) or Makefile,
and parses the corresponding configuration to extract build metadata such as:

- Compiler commands
- Source files
- Include directories
- Defined macros
- Build targets (if available)

Supports exporting results to JSON and/or HTML formats.

Usage Examples:

  # Parse CMake project and output JSON
  python -m inspect4cpp.cli.build_parse_cli myproject/ --output-json build.json

  # Parse Makefile project and output HTML
  python -m inspect4cpp.cli.build_parse_cli myproject/ --output-html build.html

  # Output both formats with pretty-printing
  python -m inspect4cpp.cli.build_parse_cli myproject/ --output-json out.json --output-html out.html --pretty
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
    help="Extract build system metadata from a C++ project using CMake or Makefile."
)
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="PROJECT_DIR",
)
@click.option(
    "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write build metadata to this file in JSON format.",
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write build metadata to this file in HTML format (table view).",
)
@click.option(
    "--pretty", is_flag=True, help="Pretty-print the JSON output with indentation."
)
def cli(path, output_json, output_html, pretty):
    """
    Analyze a C++ project directory and extract metadata from CMakeLists.txt or Makefile.

    The tool will detect which build system is present and process accordingly.

    Outputs:
        --output-json   Save structured metadata to a JSON file.
        --output-html   Render build info to an HTML file.
        --pretty        Indent JSON output for readability.
    """
    # Detect build system
    cmake_path = os.path.join(path, "CMakeLists.txt")
    makefile_path = os.path.join(path, "Makefile")

    if os.path.exists(cmake_path):
        click.echo("[INFO] Detected CMake project.")
        result = parse_cmake_project(path)
    elif os.path.exists(makefile_path):
        click.echo("[INFO] Detected Makefile project.")
        result = parse_makefile_project(path)
    else:
        click.secho(
            "[ERROR] No CMakeLists.txt or Makefile found in the given path.", fg="red"
        )
        return  # You may use `raise click.Abort()` if you prefer forced exit

    # Output JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON metadata saved to {output_json}", fg="green")
    else:
        # If no file output, print to stdout
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report saved to {output_html}", fg="green")


if __name__ == "__main__":
    cli()
