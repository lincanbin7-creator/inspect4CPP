"""
class_extractor_cli.py

Command-line interface for extracting class metadata from a C++ source file.

This tool uses libclang to analyze a C++ source file and extract rich metadata
for all top-level class definitions.

Extracted information includes:
- Class name, inheritance, location
- Methods: names, parameters, qualifiers, access specifier
- Member variables: name, type, access level
- Templates and documentation comments (if available)

Usage Examples:
  # Print extracted metadata with pretty formatting
  python -m inspect4cpp.cli.class_extractor_cli file.cpp --pretty

  # Export metadata to JSON
  python -m inspect4cpp.cli.class_extractor_cli file.cpp --output-json out.json

  # Export metadata to HTML
  python -m inspect4cpp.cli.class_extractor_cli file.cpp --output-html report.html

  # Output both JSON and HTML
  python -m inspect4cpp.cli.class_extractor_cli file.cpp --output-json out.json --output-html report.html
"""

import os
import json
import click
from clang.cindex import Index

from inspect4cpp.analyzers.class_extractor import extract_classes
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract class metadata from a C++ source file.")
@click.argument(
    "path",
    type=click.Path(exists=True, dir_okay=False, file_okay=True),
    metavar="FILE"
)
@click.option(
    "-a", "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help="Additional Clang arguments (e.g. -std=c++17, -Iinclude). Can be repeated."
)
@click.option(
    "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write class metadata to this file in JSON format."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write class metadata to this file in HTML format."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print JSON output with indentation."
)
def cli(path, clang_arg, output_json, output_html, pretty):
    """
    CLI entry point to extract class metadata from a C++ file.

    Options:
        --clang-arg     Extra compiler arguments passed to libclang (repeatable)
        --output-json   Save results to a JSON file
        --output-html   Save results to an HTML file
        --pretty        Print formatted JSON to the terminal

    If no output file is specified, JSON is printed to stdout.
    """
    index = Index.create()
    args = list(clang_arg) if clang_arg else ["-std=c++17"]

    if not clang_arg:
        click.echo("[INFO] No Clang arguments provided; using default: -std=c++17")

    click.echo(f"[INFO] Parsing: {path}")
    tu = index.parse(path, args=args)

    # Extract class information from translation unit
    result = extract_classes(tu.cursor)

    # Output to JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON saved to {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output to HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report saved to {output_html}", fg="green")

if __name__ == "__main__":
    cli()
