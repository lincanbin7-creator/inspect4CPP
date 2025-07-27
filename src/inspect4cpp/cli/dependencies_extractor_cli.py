"""
dependencies_extractor_cli.py

Command-line interface for extracting header and build dependencies from C++ projects.

This tool scans a project directory (or the directory containing a given file) to collect:
- Header dependencies via `#include` statements (local + system)
- Build dependencies from CMakeLists.txt (e.g., find_package, target_link_libraries)

It supports exporting results in JSON and/or HTML formats, and
pretty-printing to the console.

Usage Examples:
  # Pretty-print dependencies to console
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject --pretty

  # Save JSON and HTML to default 'outputs/'
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject \
      --output-json --output-html

  # Passing a single file (e.g. CMakeLists.txt)
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject/CMakeLists.txt --output-json

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.dependencies_extractor_cli ./myproject \
      --output-json --output-html --out-dir reports

Options:
  PATH               Path to the CMakeLists.txt file or project directory
  --output-json      Flag to write JSON report to the output directory
  --output-html      Flag to write HTML report (from JSON) to the output directory
  --pretty           Flag to pretty-print JSON on console or file
  --out-dir DIR      Directory where JSON/HTML outputs will be saved (default 'outputs')
"""

import os
import json
import click
from inspect4cpp.analyzers.dependencies_extractor import extract_repo_dependencies
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(help="Extract C++ header and build dependencies from a project path.")
@click.argument(
    "path", type=click.Path(exists=True, file_okay=True, dir_okay=True), metavar="PATH"
)
@click.option(
    "--output-json",
    is_flag=True,
    help="Save dependency data to the output directory in JSON format.",
)
@click.option(
    "--output-html",
    is_flag=True,
    help="Save dependency data to the output directory in HTML format.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON output for readability.",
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
    Main entry point for dependencies extractor CLI.

    - If PATH is a file, uses its parent directory as the project root.
    - Extracts header includes and CMake build dependencies.
    - Outputs combined dependency metadata.
    - Can save JSON/HTML or print to console.
    """
    # Determine project directory and mode
    is_dir = os.path.isdir(path)
    if is_dir:
        project_dir = path
        click.echo(f"[INFO] Directory mode: analyzing {project_dir}")
    else:
        project_dir = os.path.dirname(path) or "."
        click.echo(f"[INFO] File mode: using project directory {project_dir}")

    # 1) Extract dependencies with error handling
    try:
        result = extract_repo_dependencies(project_dir)
    except Exception as e:
        click.secho(f"[ERROR] Failed to extract dependencies: {e}", fg="red")
        raise click.Abort()

    # 2) Prepare output directory when writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 3) JSON report handling
    if output_json:
        # Choose filename based on mode
        if is_dir:
            json_fname = "dependencies.json"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            json_fname = f"{base}_dependencies.json"
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(result, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 4) HTML report handling
    if output_html:
        if is_dir:
            html_fname = "dependencies.html"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            html_fname = f"{base}_dependencies.html"
        html_path = os.path.join(out_dir, html_fname)
        json_output_to_html(result, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 5) Console output: print JSON when no file flags or when --pretty
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
