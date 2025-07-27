"""
metadata_extractor_cli.py

Command-line interface for extracting structured metadata from C++ source files.

This tool parses one or more C++ input files using libclang and gathers metadata such as:
- Functions
- Classes
- Structs
- Enums
- Global variables

It supports:
- File mode: analyze a single C++ source file.
- Directory mode: recursively find and analyze all C/C++ implementation files under a directory.

Output can be printed to the console, or saved as JSON and/or HTML collections.

Usage Examples:
  # Pretty-print metadata for a single file
  python -m inspect4cpp.cli.metadata_extractor_cli file.cpp --pretty

  # Analyze a directory and save JSON/HTML to default 'outputs/'
  python -m inspect4cpp.cli.metadata_extractor_cli src/ --output-json --output-html

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.metadata_extractor_cli src/ \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click
from clang.cindex import Index, TranslationUnitLoadError

from inspect4cpp.analyzers.metadata_extractor import extract_metadata_from_ast
from inspect4cpp.utils.html_utils import json_output_to_html

# Only parse implementation/source files, not headers
SOURCE_EXTS = {".c", ".cc", ".cpp", ".cxx", ".c++"}


@click.command(help="Extract structured metadata from C++ source file(s).")
@click.argument(
    "path", type=click.Path(exists=True, file_okay=True, dir_okay=True), metavar="PATH"
)
@click.option(
    "-a",
    "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help="Additional Clang compile arguments (e.g. -std=c++17, -Iinclude). Can be repeated.",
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
    Main entry point for metadata_extractor CLI.

    - Detects if PATH is a file or directory.
    - Parses one or more source files with libclang.
    - Extracts metadata (functions, classes, structs, enums, globals).
    - Outputs combined metadata.
    """
    # Prepare libclang index and compile args
    index = Index.create()
    args = list(clang_arg) if clang_arg else ["-std=c++17"]
    if not clang_arg:
        click.echo("[INFO] No Clang flags provided. Defaulting to -std=c++17")

    # Collect list of source files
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

    # Extract metadata per file with error handling
    aggregated = {}
    for src in files:
        click.echo(f"[INFO] Parsing: {src}")
        try:
            tu = index.parse(src, args=args)
        except TranslationUnitLoadError as e:
            click.secho(f"[WARNING] Failed to parse {src}: {e}", fg="yellow")
            continue
        aggregated[src] = extract_metadata_from_ast(tu.cursor)

    # Prepare output directory if needed
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # JSON report handling
    if output_json:
        if is_dir:
            json_fname = "metadata.json"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            json_fname = f"{base}_metadata.json"
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(aggregated, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # HTML report handling
    if output_html:
        if is_dir:
            html_fname = "metadata.html"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            html_fname = f"{base}_metadata.html"
        html_path = os.path.join(out_dir, html_fname)
        json_output_to_html(aggregated, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # Console output: print JSON when no file outputs or when --pretty is set
    if pretty or (not output_json and not output_html):
        click.echo(
            json.dumps(aggregated, indent=2 if pretty else None, ensure_ascii=False)
        )


if __name__ == "__main__":
    cli()
