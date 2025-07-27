"""
inline_comment_extractor_cli.py

Command-line interface for extracting inline documentation comments from C++ source files.

This tool parses one or more C/C++ files using Clang's AST and extracts raw doc comments
(e.g., `///`, `/** */`) associated with declarations (classes, structs, functions, methods).

It supports:
- File mode: analyze a single C++ source file.
- Directory mode: recursively find and analyze all C/C++ source/header files under a directory.

Output can be printed to the console, or saved as JSON and/or HTML.

Usage Examples:
  # Pretty-print comments for a single file
  python -m inspect4cpp.cli.inline_comment_extractor_cli file.cpp --pretty

  # Analyze a directory and save JSON/HTML to default 'outputs/' directory
  python -m inspect4cpp.cli.inline_comment_extractor_cli src/ --output-json --output-html

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.inline_comment_extractor_cli src/ \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click
from pathlib import Path

from inspect4cpp.analyzers.inline_comment_extractor import (
    extract_comments_from_files,
)
from inspect4cpp.utils.html_utils import json_output_to_html

# Only parse implementation/source and header files
SOURCE_EXTS = (".c", ".cc", ".cpp", ".cxx", ".c++", ".h", ".hpp")


@click.command(help="Extract inline doc comments from C/C++ source file(s).")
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
    Main entry point for inline_comment_extractor CLI.

    - Detects if PATH is a file or directory.
    - Collects all .cpp/.h/.hpp/.c/.cc/.cxx/.c++ files.
    - Extracts inline documentation comments via Clang AST.
    - Outputs combined results.
    """
    # Prepare clang arguments
    clang_args = list(clang_arg) if clang_arg else []
    if not clang_args:
        click.echo("[INFO] No Clang flags provided; using defaults.")

    # Collect files
    files = []
    is_dir = os.path.isdir(path)
    if is_dir:
        click.echo(f"[INFO] Directory mode: scanning {path}")
        for root, _, names in os.walk(path):
            for fn in names:
                if Path(fn).suffix.lower() in SOURCE_EXTS:
                    files.append(os.path.join(root, fn))
    else:
        click.echo(f"[INFO] File mode: analyzing {path}")
        if Path(path).suffix.lower() in SOURCE_EXTS:
            files = [path]
        else:
            click.secho(f"[WARNING] Skipping non-source file: {path}", fg="yellow")

    if not files:
        click.secho("[ERROR] No source files found to analyze.", fg="red")
        raise click.Abort()

    # Base directory for relative paths
    base_dir = path if is_dir else os.path.dirname(path) or "."

    # Extract comments
    click.echo(f"[INFO] Parsing {len(files)} file(s) for inline comments...")
    results = extract_comments_from_files(files, clang_args, base_dir)

    # Prepare output directory
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # Determine output filenames
    if is_dir:
        json_fname = "comments.json"
        html_fname = "comments.html"
    else:
        base = Path(path).stem
        json_fname = f"{base}_comments.json"
        html_fname = f"{base}_comments.html"

    # JSON output
    if output_json:
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(results, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # HTML output
    if output_html:
        html_path = os.path.join(out_dir, html_fname)
        json_output_to_html(results, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # Console output
    if pretty or (not output_json and not output_html):
        click.echo(
            json.dumps(results, indent=2 if pretty else None, ensure_ascii=False)
        )


if __name__ == "__main__":
    cli()
