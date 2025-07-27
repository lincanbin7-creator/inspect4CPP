"""
body_detector_cli.py

Command-line interface for extracting metadata from C++ function bodies.

This CLI tool leverages LibClang to parse C and C++ source files, identify all
non-`main()` function definitions, and extract detailed metadata for each.

Features:
- **Source discovery**: Accepts a single file or a directory; recursively finds all
  C/C++ source files when given a directory.
- **Function analysis**: Gathers name, return type, argument list, location
  (line & column), and full body text for each function definition.
- **Flexible output**:
  - **Console**: Pretty-print JSON to stdout with `--pretty` or default
    minimal JSON when no file output requested.
  - **JSON**: Save structured JSON report to a default or specified directory.
  - **HTML**: Generate an HTML report from JSON for easy browsing.

Usage Examples:

  # Analyze a directory and pretty-print JSON to console
  python -m inspect4cpp.cli.body_detector_cli src/ --pretty

  # Save both JSON and HTML reports to default 'outputs/' directory
  python -m inspect4cpp.cli.body_detector_cli project/ \
      --output-json --output-html

  # Analyze a single file and pretty-print
  python -m inspect4cpp.cli.body_detector_cli example.cpp --pretty

  # Save outputs to a custom folder 'reports'
  python -m inspect4cpp.cli.body_detector_cli src/ \
      --output-json --output-html --out-dir=reports

  # Output file naming conventions:
  #   Directory mode: <out_dir>/body.json, <out_dir>/body.html
  #   File mode:      <out_dir>/<basename>_body.json, <out_dir>/<basename>_body.html
"""

import os
import json
import click
from inspect4cpp.analyzers.body_detector import extract_function_body_features
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command()
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True),
    metavar="PATH",
)
@click.option(
    "--output-json",
    is_flag=True,
    help="Save JSON report to default or specified output directory.",
)
@click.option(
    "--output-html",
    is_flag=True,
    help="Save HTML report (generated from JSON) to the output directory.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON result to stdout with indentation.",
)
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Folder to write JSON/HTML outputs when file flags are used.",
)
def cli(path, output_json, output_html, pretty, out_dir):
    """
    Analyze all non-main C/C++ function definitions in PATH and output metadata.

    PATH may be a single C/C++ source file or a directory containing multiple
    source files. The tool uses LibClang via `extract_function_body_features`
    to parse and extract metadata.

    Depending on flags, results can be printed to console or saved as JSON/HTML.
    """
    # Determine project root and collect function-body metadata
    if os.path.isdir(path):
        # Directory mode: parse all source files under 'path'
        project_root = path
        metadata = extract_function_body_features(project_root)
    else:
        # File mode: parse parent directory, then filter results to this file
        project_root = os.path.dirname(path) or "."
        all_meta = extract_function_body_features(project_root)
        relpath = os.path.relpath(path, start=project_root)
        # Only include entries for this single file
        metadata = {relpath: all_meta.get(relpath, [])}

    click.echo(
        f"[INFO] Analyzed {'directory' if os.path.isdir(path) else 'file'}: {path}"
    )

    # Prepare output directory if file-based outputs are requested
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # JSON report handling
    if output_json:
        # Choose filename: generic 'body' for directory, '<base>_body' for file
        if os.path.isdir(path):
            json_path = os.path.join(out_dir, "body.json")
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            json_path = os.path.join(out_dir, f"{base}_body.json")
        # Write JSON with or without pretty indentation
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(metadata, jf, indent=2 if pretty else None)
        click.echo(f"[INFO] JSON written to: {json_path}")

    # HTML report handling (converts JSON to HTML)
    if output_html:
        if os.path.isdir(path):
            html_path = os.path.join(out_dir, "body.html")
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            html_path = os.path.join(out_dir, f"{base}_body.html")
        json_output_to_html(metadata, output_path=html_path)
        click.echo(f"[INFO] HTML written to: {html_path}")

    # Default or pretty console output: dumps JSON to stdout
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(metadata, indent=2 if pretty else None))


if __name__ == "__main__":
    cli()
