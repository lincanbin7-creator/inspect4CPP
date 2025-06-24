import os
import json
import click

from inspect4cpp.analyzers.build_parser import parse_cmake_project, parse_makefile_project
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract build system metadata from a C++ project using CMake or Makefile.")
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    metavar="PROJECT_DIR"
)
@click.option(
    "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write build metadata to this file in JSON format."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write build metadata to this file in HTML format (table view)."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print the JSON output with indentation."
)
def cli(path, output_json, output_html, pretty):
    """
    CLI tool to analyze a C++ project directory and extract metadata from
    its CMakeLists.txt or Makefile.

    Examples:

      python -m inspect4cpp.cli.build_parse_cli myproject/ --output-json build.json

      python -m inspect4cpp.cli.build_parse_cli myproject/ --output-html build.html

      python -m inspect4cpp.cli.build_parse_cli myproject/ --output-json build.json --output-html build.html
    """
    # Determine which build system to parse
    if os.path.exists(os.path.join(path, "CMakeLists.txt")):
        click.echo("[INFO] Detected CMake project.")
        result = parse_cmake_project(path)
    elif os.path.exists(os.path.join(path, "Makefile")):
        click.echo("[INFO] Detected Makefile project.")
        result = parse_makefile_project(path)
    else:
        click.echo("[ERROR] No CMakeLists.txt or Makefile found in the given path.")
        return

    # Output JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON metadata saved to {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output HTML
    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.secho(f"[INFO] HTML report saved to {output_html}", fg="green")

if __name__ == "__main__":
    cli()