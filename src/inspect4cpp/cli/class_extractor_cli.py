"""
class_extractor_cli.py

Command-line interface for extracting class metadata from C++ source files.

This tool parses one or more C++ input files using libclang and extracts rich
metadata for all top-level class definitions in each translation unit.

It supports:
- File mode: analyze a single C++ source file.
- Directory mode: recursively find and analyze all C/C++ implementation files under a directory.

Output can be printed to the console, or saved as JSON and/or HTML collections.

Usage Examples:
  # Pretty-print metadata for a single file
  python -m inspect4cpp.cli.class_extractor_cli file.cpp --pretty

  # Analyze a directory and save JSON/HTML to default 'outputs/'
  python -m inspect4cpp.cli.class_extractor_cli src/ --output-json --output-html

  # Analyze directory and print JSON to console
  python -m inspect4cpp.cli.class_extractor_cli src/ --pretty

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.class_extractor_cli src/ \
      --output-json --output-html --out-dir reports

Options:
  PATH               Path to a C++ source file or directory of sources
  -a, --clang-arg    Additional Clang arguments (e.g. -std=c++17, -Iinclude). Can repeat
  --output-json      Flag to write JSON report to the output directory
  --output-html      Flag to write HTML report (generated from JSON) to the output directory
  --pretty           Flag to pretty-print JSON (console or file) with indentation
  --out-dir DIR      Directory where JSON/HTML outputs will be saved (default 'outputs')
"""

import os
import json
import click
from clang.cindex import Index, TranslationUnitLoadError

from inspect4cpp.analyzers.class_extractor import extract_classes
from inspect4cpp.utils.html_utils import json_output_to_html

# Only parse implementation/source files, not headers
SOURCE_EXTS = {".c", ".cc", ".cpp", ".cxx", ".c++"}


@click.command(help="Extract class metadata from C++ source file(s).")
@click.argument(
    "path", type=click.Path(exists=True, file_okay=True, dir_okay=True), metavar="PATH"
)
@click.option(
    "-a",
    "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help="Additional Clang arguments (e.g. -std=c++17, -Iinclude). Can be repeated.",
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
def cli(path, clang_arg, output_json, output_html, pretty, out_dir):
    """
    Main entry point for class extractor CLI.

    - Detects if PATH is a file or directory.
    - Parses one or more source files with libclang.
    - Extracts class metadata (name, methods, variables, inheritance).
    - Outputs combined metadata.
    """
    # Prepare libclang index and args
    index = Index.create()
    args = list(clang_arg) if clang_arg else ["-std=c++17"]
    if not clang_arg:
        click.echo("[INFO] No Clang flags provided. Defaulting to -std=c++17")

    # Determine mode and collect source files
    files = []
    is_dir = os.path.isdir(path)
    if is_dir:
        click.echo(f"[INFO] Directory mode: scanning {path}")
        for root, _, filenames in os.walk(path):
            for fname in filenames:
                if os.path.splitext(fname)[1] in SOURCE_EXTS:
                    files.append(os.path.join(root, fname))
    else:
        click.echo(f"[INFO] File mode: analyzing {path}")
        if os.path.splitext(path)[1] in SOURCE_EXTS:
            files = [path]
        else:
            click.secho(f"[WARNING] Skipping non-source file: {path}", fg="yellow")

    if not files:
        click.secho("[ERROR] No implementation files found to analyze.", fg="red")
        raise click.Abort()

    # Extract class metadata per file with error handling
    aggregated = {}
    for src in files:
        click.echo(f"[INFO] Parsing and extracting classes from: {src}")
        try:
            tu = index.parse(src, args=args)
        except TranslationUnitLoadError as e:
            click.secho(f"[WARNING] Failed to parse {src}: {e}", fg="yellow")
            continue
        aggregated[src] = extract_classes(tu.cursor)

    # Prepare output directory if needed
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # JSON report handling
    if output_json:
        if is_dir:
            json_filename = "classes.json"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            json_filename = f"{base}_classes.json"
        json_path = os.path.join(out_dir, json_filename)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(aggregated, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # HTML report handling
    if output_html:
        if is_dir:
            html_filename = "classes.html"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            html_filename = f"{base}_classes.html"
        html_path = os.path.join(out_dir, html_filename)
        json_output_to_html(aggregated, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # Console output: print JSON when no files or pretty flag
    if pretty or (not output_json and not output_html):
        click.echo(
            json.dumps(aggregated, indent=2 if pretty else None, ensure_ascii=False)
        )


if __name__ == "__main__":
    cli()
