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

Output can be printed to the console or saved as JSON and/or HTML.

Usage Examples:
  # Print classification result to console
  python -m inspect4cpp.cli.software_type_detector_cli /my/project --pretty

  # Save JSON and HTML to default 'outputs/' directory
  python -m inspect4cpp.cli.software_type_detector_cli /my/project --output-json --output-html

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.software_type_detector_cli /my/project \
      --output-json --output-html --out-dir reports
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
    "path", type=click.Path(exists=True, file_okay=False, dir_okay=True), metavar="PATH"
)
@click.option(
    "--output-json",
    is_flag=True,
    help="Save classification result to the output directory in JSON format.",
)
@click.option(
    "--output-html",
    is_flag=True,
    help="Save classification result to the output directory in HTML format.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON output to stdout or file with indentation.",
)
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Directory to write JSON/HTML outputs when file flags are used.",
)
def cli(path, output_json, output_html, pretty, out_dir):
    """
    Main entry point for software_type_detector CLI.

    - Analyzes the given project directory.
    - Classifies it as library, application, package, script, or unknown.
    - Outputs result in JSON and/or HTML, or prints to console.
    """
    click.echo(f"[INFO] Classifying repository: {path}")

    # 1) Classify repository
    try:
        repo_type = classify_repo_type(path)
        result = {"type": repo_type}
    except Exception as e:
        click.secho(f"[ERROR] Failed to classify repository: {e}", fg="red")
        raise click.Abort()

    # 2) Prepare output directory if writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 3) JSON report handling
    if output_json:
        json_fname = "type.json"
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(result, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 4) HTML report handling
    if output_html:
        html_fname = "type.html"
        html_path = os.path.join(out_dir, html_fname)
        json_output_to_html(result, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 5) Console output: print JSON when no file outputs or when --pretty
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
