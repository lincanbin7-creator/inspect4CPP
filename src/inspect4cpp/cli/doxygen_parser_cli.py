"""
doxygen_parser_cli.py

Command-line interface for extracting structured documentation from Doxygen-generated XML output.

This tool parses a Doxygen XML directory (typically under 'build/xml') to extract:
- Function documentation (brief, detailed, parameters, return)
- Class and member documentation
- File/module-level comments if present

Supports exporting to JSON and HTML formats, and pretty-printing to the console.

Usage Examples:
  # Pretty-print structured docs to console
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml --pretty

  # Save both JSON and HTML to default 'outputs/' directory
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-json --output-html

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click

from inspect4cpp.analyzers.doxygen_parser import parse_doxygen_xml
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(
    help="Extract class and function documentation from a Doxygen XML directory."
)
@click.argument(
    "xml_dir",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="DOXYGEN_XML_DIR",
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
    help="Directory to write JSON/HTML outputs when file flags are used.",
)
def cli(xml_dir, output_json, output_html, pretty, out_dir):
    """
    Parse a Doxygen XML output directory and extract structured documentation.

    - Reads all XML files under DOXYGEN_XML_DIR.
    - Extracts functions, classes, and file-level docs.
    - Outputs combined documentation metadata.
    - Can save JSON/HTML or print to console.
    """
    click.echo(f"[INFO] Parsing Doxygen XML from: {xml_dir}")

    # 1) Parse and extract
    try:
        result = parse_doxygen_xml(xml_dir)
    except Exception as e:
        click.secho(f"[ERROR] Failed to parse Doxygen XML: {e}", fg="red")
        raise click.Abort()

    # 2) Prepare output directory if writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 3) JSON report
    if output_json:
        json_name = "docs.json"
        json_path = os.path.join(out_dir, json_name)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(result, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 4) HTML report
    if output_html:
        html_name = "docs.html"
        html_path = os.path.join(out_dir, html_name)
        json_output_to_html(result, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 5) Console output: print JSON if no files or when --pretty
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
