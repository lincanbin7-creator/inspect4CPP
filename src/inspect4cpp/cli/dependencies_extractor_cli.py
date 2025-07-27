"""
dependencies_extractor_cli.py

Command-line interface for extracting header and build dependencies from a C++ project.

This tool scans the given project directory and collects:
- Header dependencies via `#include` statements (local + system)
- Build dependencies from CMakeLists.txt (e.g., find_package, target_link_libraries)

Output can be formatted as JSON or rendered to HTML for reporting.

Usage Examples:
  # Print dependencies to terminal (pretty)
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject --pretty

  # Export results to JSON
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject --output-json deps.json

  # Export results to HTML
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject --output-html deps.html

  # Export both formats
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject --output-json deps.json --output-html deps.html
"""

import os
import json
import click
from inspect4cpp.analyzers.dependencies_extractor import extract_repo_dependencies
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract C++ dependencies from a source directory.")
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="DIRECTORY"
)
@click.option(
    "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write extracted dependency data to a JSON file."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write extracted dependency data to an HTML report."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print the JSON output (indentation)."
)
def cli(path, output_json, output_html, pretty):
    """
    Analyze a C++ project directory and extract header-level and CMake dependencies.

    Outputs:
        --output-json   Save to JSON format
        --output-html   Save to HTML table format
        --pretty        Pretty-print output in console

    If no output path is given, JSON is printed to stdout.
    """
    click.echo(f"[INFO] Analyzing dependencies in: {path}")
    
    try:
        result = extract_repo_dependencies(path)
    except Exception as e:
        click.secho(f"[ERROR] Failed to extract dependencies: {e}", fg="red")
        return

    # Save JSON output if specified
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON output saved to: {output_json}", fg="green")
    else:
        # Default to printing to console
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Save HTML output if specified
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report saved to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()
