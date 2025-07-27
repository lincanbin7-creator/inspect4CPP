"""
main_detector_cli.py

Command-line interface to detect `main` function definitions in C/C++ source files.

This tool scans a file or directory of C/C++ sources and identifies:
- Location of `main()` functions
- Signatures (e.g., argc/argv)
- Return types and other metadata (if applicable)

Supports exporting results in JSON and/or HTML formats, and
pretty-printing to the console.

Usage Examples:
  # Pretty-print results to console
  python -m inspect4cpp.cli.main_detector_cli src/ --pretty

  # Save JSON and HTML to default 'outputs/' directory
  python -m inspect4cpp.cli.main_detector_cli src/ \
      --output-json --output-html

  # Analyze a single file and save to custom folder
  python -m inspect4cpp.cli.main_detector_cli example.cpp \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click

from inspect4cpp.analyzers.main_detector import detect_main_functions
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(help="Detect `main()` in C/C++ file(s) or directory.")
@click.argument(
    "path", type=click.Path(exists=True, file_okay=True, dir_okay=True), metavar="PATH"
)
@click.option(
    "--output-json", is_flag=True, help="Save JSON report to the output directory."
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
    help="Pretty-print JSON result to stdout or file with indentation.",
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
    Main entry point for main_detector CLI.

    - Determines if PATH is a file or directory.
    - Scans sources to find `main()` functions.
    - Outputs results in JSON and/or HTML, or prints to console.
    """
    # Determine mode and project root
    is_dir = os.path.isdir(path)
    if is_dir:
        project_root = path
        click.echo(f"[INFO] Directory mode: scanning {project_root}")
    else:
        project_root = os.path.dirname(path) or "."
        click.echo(
            f"[INFO] File mode: scanning project dir {project_root} (will filter for {path})"
        )

    # 1) Detect main functions in project_root
    try:
        all_results = detect_main_functions(project_root)
    except Exception as e:
        click.secho(f"[ERROR] Failed to detect main functions: {e}", fg="red")
        raise click.Abort()

    # 2) If file mode, filter results to just that file (use relative path)
    if not is_dir:
        rel = os.path.relpath(path, start=project_root)
        filtered = {}
        if rel in all_results:
            filtered[rel] = all_results[rel]
        else:
            click.secho(f"[WARNING] No `main()` found in {path}", fg="yellow")
        results = filtered
    else:
        results = all_results

    # 3) Prepare output directory
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 4) JSON report handling
    if output_json:
        if is_dir:
            json_fname = "main.json"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            json_fname = f"{base}_main.json"
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(results, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 5) HTML report handling
    if output_html:
        if is_dir:
            html_fname = "main.html"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            html_fname = f"{base}_main.html"
        html_path = os.path.join(out_dir, html_fname)
        json_output_to_html(results, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 6) Console output
    if pretty or (not output_json and not output_html):
        click.echo(
            json.dumps(results, indent=2 if pretty else None, ensure_ascii=False)
        )


if __name__ == "__main__":
    cli()
