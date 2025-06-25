import os
import json
import click
from inspect4cpp.analyzers.body_detector import detect_body_features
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
    help="Pretty-print JSON output in console and file.",
)
def cli(path, output_json, output_html, pretty):
    """
    Extract non-main function features from a C/C++ project or file.

    This CLI tool scans the given PATH for C/C++ source files and uses Clang AST
    to extract metadata about all top-level functions except 'main'.

    Output:
    - JSON structure grouped by source file.
    - Each function includes name, return type, parameters, location, and source code.

    Examples:
        PYTHONPATH=src python -m inspect4cpp.cli.body_detection_cli ./my_project \\
            --output-json body.json --output-html body.html --pretty
    """
    click.echo(f"[INFO] Scanning for body functions (excluding main) in: {path}")
    result = detect_body_features(path)

    # Output to JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None)
        click.echo(f"[INFO] JSON output written to: {output_json}")

    # Output to HTML
    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.echo(f"[INFO] HTML output written to: {output_html}")

    # Console output
    if pretty or not output_json:
        click.echo(json.dumps(result, indent=2 if pretty else None))

if __name__ == "__main__":
    cli()