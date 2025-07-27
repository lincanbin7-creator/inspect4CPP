"""
main_detector_cli.py

Command-line interface to detect `main` function definitions in a C/C++ file or directory.

This tool recursively scans C/C++ source files and identifies:
- Location of `main()` functions
- Signatures (e.g., argc/argv)
- Return types and other metadata (if applicable)

Supports exporting results in JSON and HTML formats.

Usage Examples:
  # Print result to console
  python -m inspect4cpp.cli.main_detector_cli src/ --pretty

  # Export result to JSON
  python -m inspect4cpp.cli.main_detector_cli src/ --output-json main_results.json

  # Export to both JSON and HTML
  python -m inspect4cpp.cli.main_detector_cli src/ --output-json out.json --output-html out.html
"""

import os
import json
import click
from clang.cindex import Index  # Optional here, but could be used internally
from inspect4cpp.analyzers.main_detector import detect_main_functions
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Detect `main()` function(s) from a C/C++ file or directory.")
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True),
    metavar="PATH"
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    help="Path to save main function results as JSON."
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    help="Path to save main function results as HTML."
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON to console or file."
)
def cli(path, output_json, output_html, pretty):
    """
    Analyze C/C++ source(s) to detect `main()` function definitions.

    Outputs:
        --output-json   Save to structured JSON
        --output-html   Render as readable HTML table
        --pretty        Pretty-print JSON in file or stdout

    If no output file is specified, the result is printed to the console.
    """
    click.echo(f"[INFO] Scanning for main functions in: {path}")

    try:
        result = detect_main_functions(path)
    except Exception as e:
        click.secho(f"[ERROR] Failed to detect main functions: {e}", fg="red")
        return

    # Output to JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON output written to: {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output to HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML output written to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()
