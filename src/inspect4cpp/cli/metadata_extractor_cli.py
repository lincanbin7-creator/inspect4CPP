import os
import json
import click
from clang.cindex import Index

from inspect4cpp.analyzers.metadata_extractor import extract_metadata_from_ast
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(
    help="Extract metadata (functions, classes, structs, etc.) from a C++ source file."
)
@click.argument(
    "path", type=click.Path(exists=True, dir_okay=False, file_okay=True), metavar="FILE"
)
@click.option(
    "-a",
    "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help="Additional Clang compile arguments (e.g. -std=c++17, -Iinclude). Can be repeated.",
)
@click.option(
    "--output-json",
    "output_json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write metadata to this file in JSON format.",
)
@click.option(
    "--output-html",
    "output_html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write metadata to this file in HTML format (table view).",
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print the JSON output (indentation and formatting).",
)
def cli(path, clang_arg, output_json, output_html, pretty):
    """
    Command-line interface for extracting structured metadata from a C++ source file.

    Supported metadata includes:
    - Functions
    - Structs
    - Classes
    - Global variables
    - Enums

    You can export the result as JSON (--output-json) or as a human-readable HTML report (--output-html).

    \b
    Examples:
      # Print metadata to terminal (pretty-printed)
      python -m inspect4cpp.cli.metadata_extractor_cli tests/example.cpp --pretty

      # Export metadata to a JSON file
      python -m inspect4cpp.cli.metadata_extractor_cli tests/example.cpp --output-json outputs/meta.json

      # Export metadata to HTML
      python -m inspect4cpp.cli.metadata_extractor_cli tests/example.cpp --output-html outputs/meta.html

      # Export both JSON and HTML
      python -m inspect4cpp.cli.metadata_extractor_cli tests/example.cpp --output-json outputs/meta.json --output-html outputs/meta.html
    """
    index = Index.create()
    args = list(clang_arg) if clang_arg else ["-std=c++17"]

    click.echo(f"[INFO] Parsing {path}")
    tu = index.parse(path, args=args)
    metadata = extract_metadata_from_ast(tu.cursor)

    # Output to JSON file
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to {output_json}", fg="green")
    else:
        # Print to stdout
        click.echo(
            json.dumps(metadata, indent=2 if pretty else None, ensure_ascii=False)
        )

    # Output to HTML file
    if output_html:
        json_output_to_html(metadata, output_html)
        click.secho(f"[INFO] HTML report written to {output_html}", fg="green")


if __name__ == "__main__":
    cli()
