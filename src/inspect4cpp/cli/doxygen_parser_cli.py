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
    Parse Doxygen XML output directory to extract structured documentation for classes and functions.

    Examples:

      python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-json docs.json

      python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-html docs.html

      python -m inspect4cpp.cli.doxygen_parser_cli build/xml --output-json docs.json --output-html docs.html --pretty
    """
    click.echo(f"[INFO] Parsing Doxygen XML from: {xml_dir}")
    result = parse_doxygen_xml(xml_dir)

    # Save to JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Save to HTML
    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report written to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()