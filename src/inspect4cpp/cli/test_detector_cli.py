"""
test_detector_cli.py

Command-line interface to detect C/C++ test files in a given path.

Detection is based on:
- Filename patterns (e.g. test_*.cpp, *_test.cpp)
- Directory names (e.g. "tests", "test")
- Optional content inspection (looking for known testing frameworks)

Supported output formats: JSON and HTML.

Usage Examples:
  # Detect tests and print to console
  python -m inspect4cpp.cli.test_detector_cli ./src --pretty

  # Save results to JSON
  python -m inspect4cpp.cli.test_detector_cli ./ --output-json tests.json

  # Save results to HTML
  python -m inspect4cpp.cli.test_detector_cli ./tests --output-html tests.html

  # Disable content-based detection (name/dir only)
  python -m inspect4cpp.cli.test_detector_cli ./ --no-content-check --pretty
"""

import os
import json
import click

from inspect4cpp.analyzers.test_detector import detect_test_files
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Detect C/C++ test files using naming conventions and optional content analysis.")
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True),
    metavar="PATH"
)
@click.option(
    "--no-content-check",
    is_flag=True,
    help="Skip content-based verification; use only naming and directory conventions."
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    metavar="JSON_FILE",
    help="Write detected test file list to JSON_FILE."
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    metavar="HTML_FILE",
    help="Write detected test file list as HTML report to HTML_FILE."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print JSON output to console or file."
)
def cli(path, no_content_check, output_json, output_html, pretty):
    """
    Detect test files in a C/C++ project directory or file.

    Options:
        --no-content-check   Skip file content scan; detect by name/path only
        --output-json        Save result to JSON file
        --output-html        Save result to HTML report
        --pretty             Format JSON output (stdout or file)

    If no output is specified, result is printed to console.
    """
    content_check = not no_content_check

    click.echo(f"[INFO] Detecting test files in: {path}")
    test_files = detect_test_files(path, content_check=content_check)

    result = {"test_files": test_files}

    # Output to JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output to HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML written to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()
