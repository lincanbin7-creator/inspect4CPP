import os
import json
import click
from clang.cindex import Index

from inspect4cpp.analyzers.function_extractor import extract_functions
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract function metadata from a C++ source file.")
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
    help="Write function metadata to this file in JSON format."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write function metadata to this file in HTML format."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print JSON output with indentation."
)
def cli(path, clang_arg, output_json, output_html, pretty):
    """
    CLI tool to extract structured function metadata from C++ source code.

    Supported metadata includes:
    - Function names, types, and signatures
    - Return values, call expressions, and source code
    - Modifiers (static, virtual), class context, access level

    \b
    Examples:
      # Print extracted functions to terminal
      python -m inspect4cpp.cli.function_extractor_cli tests/example.cpp --pretty

      # Save function metadata as JSON
      python -m inspect4cpp.cli.function_extractor_cli tests/example.cpp --output-json out/functions.json

      # Save function metadata as HTML report
      python -m inspect4cpp.cli.function_extractor_cli tests/example.cpp --output-html out/functions.html

      # Save both formats
      python -m inspect4cpp.cli.function_extractor_cli tests/example.cpp --output-json out/f.json --output-html out/f.html
    """
    index = Index.create()
    args = list(clang_arg) if clang_arg else ["-std=c++17"]

    click.echo(f"[INFO] Parsing: {path}")
    tu = index.parse(path, args=args)
    result = extract_functions(tu.cursor, file_path=path)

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
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report saved to {output_html}", fg="green")

if __name__ == "__main__":
    cli()