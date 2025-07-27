"""
doxygen_parser_cli.py

Command-line interface for extracting structured documentation from Doxygen-generated XML output.

This tool parses Doxygen XML (typically found under 'build/xml') to extract:
- Function documentation (brief, detailed, parameters, return)
- Class and member documentation
- File/module-level comments if present

Supports exporting to JSON and HTML formats for further analysis or presentation.

Usage Examples:
  # Print structured documentation to console
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml --pretty

  # Export to JSON file
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-json docs.json

  # Export to HTML file
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-html docs.html

  # Export to both
  python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-json docs.json --output-html docs.html --pretty
"""

import os
import json
import click

from inspect4cpp.analyzers.doxygen_parser import parse_doxygen_xml
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract class and function documentation from Doxygen-generated XML directory.")
@click.argument(
    "xml_dir",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="DOXYGEN_XML_DIR"
)
@click.option(
    "--output-json",
    type=click.Path(),
    help="Write the extracted documentation to a JSON file."
)
@click.option(
    "--output-html",
    type=click.Path(),
    help="Write the extracted documentation to an HTML file."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print the JSON output with indentation."
)
def cli(xml_dir, output_json, output_html, pretty):
    """
    Parse a Doxygen XML output directory and extract structured documentation.

    Options:
        --output-json   Save extracted data to a JSON file
        --output-html   Save extracted data to an HTML file
        --pretty        Format JSON with indentation (for readability)
    """
    click.echo(f"[INFO] Parsing Doxygen XML from: {xml_dir}")
    
    try:
        result = parse_doxygen_xml(xml_dir)
    except Exception as e:
        click.secho(f"[ERROR] Failed to parse Doxygen XML: {e}", fg="red")
        return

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
        click.secho(f"[INFO] HTML report written to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()
