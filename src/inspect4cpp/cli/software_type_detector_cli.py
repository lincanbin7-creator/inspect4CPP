"""
software_type_detector_cli.py

CLI to classify a repository's software type: library, application, package, script, or unknown.
"""
import os
import json
import click

# Import the classification function
from inspect4cpp.analyzers.software_type_detector import classify_repo_type
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(
    help=
    """
Classify a repository at PATH as one of: library, application, package, script, or unknown.
"""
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
    help="Pretty-print JSON output to console."
)
def cli(path, output_json, output_html, pretty):
    """
    Classify software type of the repository at PATH.

    Examples:
      python -m inspect4cpp.cli.software_type_detector_cli /my/project --pretty
      python -m inspect4cpp.cli.software_type_detector_cli /my/project -o type.json --output-html type.html
    """
    # Perform classification
    click.echo(f"[INFO] Classifying repository: {path}")
    repo_type = classify_repo_type(path)
    result = {"type": repo_type}

    # Output JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or '.', exist_ok=True)
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2 if pretty else None)
        click.secho(f"[INFO] JSON written to {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None))

    # Output HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or '.', exist_ok=True)
        html_content = json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML written to {output_html}", fg="green")

if __name__ == "__main__":
    cli()