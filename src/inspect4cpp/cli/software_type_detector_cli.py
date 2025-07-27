"""
software_type_detector_cli.py

Command-line interface for classifying the software type of a repository.

Possible types:
- library
- application
- package
- script
- unknown

Classification is based on project structure, files (e.g., CMakeLists, setup.py), and source characteristics.

Usage Examples:
  # Print classification result to console
  python -m inspect4cpp.cli.software_type_detector_cli /my/project --pretty

  # Save classification to JSON and HTML
  python -m inspect4cpp.cli.software_type_detector_cli /my/project -o outputs/type.json --output-html outputs/type.html
"""

import os
import json
import click

from inspect4cpp.analyzers.software_type_detector import classify_repo_type
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(
    help="Classify a repository as library, application, package, script, or unknown."
)
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="PATH"
)
@click.option(
    "-o", "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write classification result to JSON file."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write classification result to HTML report."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print JSON output to console or file."
)
def cli(path, output_json, output_html, pretty):
    """
    Classify the software type of the given project directory.

    Options:
        -o, --output-json   Path to write classification result in JSON
        --output-html       Path to write result in HTML format
        --pretty            Pretty-print output

    If no output is specified, result will be printed to stdout.
    """
    click.echo(f"[INFO] Classifying repository: {path}")
    try:
        repo_type = classify_repo_type(path)
        result = {"type": repo_type}
    except Exception as e:
        click.secho(f"[ERROR] Failed to classify repository: {e}", fg="red")
        return

    # Output JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML written to {output_html}", fg="green")

if __name__ == "__main__":
    cli()
