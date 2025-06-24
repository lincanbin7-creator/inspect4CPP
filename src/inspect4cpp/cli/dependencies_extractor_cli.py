import os
import json
import click
from inspect4cpp.analyzers.dependencies_extractor import extract_repo_dependencies
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract C/C++ dependencies from a source directory.")
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="DIRECTORY"
)
@click.option(
    "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Path to write extracted dependencies in JSON format."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Path to write extracted dependencies in HTML format."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print the JSON output with indentation."
)
def cli(path, output_json, output_html, pretty):
    """
    Analyze a C/C++ project directory and extract header-level and CMake dependencies.

    Extracted metadata includes:
    - System and local `#include` headers
    - External libraries from CMakeLists.txt

    \b
    Examples:
      # Print results to console
      python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject

      # Export to JSON and HTML
      python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject --output-json out/deps.json --output-html out/deps.html
    """
    click.echo(f"[INFO] Analyzing dependencies in: {path}")
    try:
        result = extract_repo_dependencies(path)
    except Exception as e:
        click.secho(f"[ERROR] Failed to extract dependencies: {e}", fg="red")
        return

    # Output to JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON output saved to: {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output to HTML
    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report saved to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()