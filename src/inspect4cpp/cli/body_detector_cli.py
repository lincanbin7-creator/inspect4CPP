"""
body_detector_cli.py

Command-line interface for extracting metadata from C++ function bodies.

This tool analyzes C++ source files in a given path (single file or directory)
and extracts metadata from top-level function definitions, excluding `main()`.

Features:
- Extract function name, return type, parameters, location, and body.
- Export results to JSON and/or HTML report.
- Optionally pretty-print output to the console.

Usage Examples:

  # Analyze functions and print results nicely to console
  python -m inspect4cpp.cli.body_detector_cli src/ --pretty

  # Export results to JSON and HTML
  python -m inspect4cpp.cli.body_detector_cli project/ --output-json out.json --output-html report.html

  # Analyze a single file
  python -m inspect4cpp.cli.body_detector_cli example.cpp --pretty
"""

import os
import json
import click
from inspect4cpp.analyzers.body_detector import extract_function_body_features
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command()
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True),
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    help="Path to save JSON output.",
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    help="Path to save HTML output.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON output to the console.",
)
def cli(path, output_json, output_html, pretty):
    """
    CLI entry point to analyze non-main C++ functions in PATH.

    PATH can be a C++ source file or a directory containing source files.
    Metadata extracted includes return type, name, parameters, and body text.

    Options:
        --output-json   Save structured result to JSON
        --output-html   Export result to an HTML report
        --pretty        Format JSON nicely in console output
    """
    click.echo(f"[INFO] Analyzing non-main functions in: {path}")

    # Extract metadata from C++ functions
    result = extract_function_body_features(path)

    # Save JSON result if requested
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None)
        click.echo(f"[INFO] JSON written to: {output_json}")

    # Save HTML report if requested
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.echo(f"[INFO] HTML written to: {output_html}")

    # Print result to console if --pretty or no file output given
    if pretty or not output_json:
        click.echo(json.dumps(result, indent=2 if pretty else None))


if __name__ == "__main__":
    cli()
