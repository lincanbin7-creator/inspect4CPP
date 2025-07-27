"""
structure_tree_cli.py

Command-line interface for generating a directory tree structure from a C/C++ project directory.

This tool builds a nested tree representation of the file layout, filtered by extension
and optionally including hidden files/folders.

Supported extensions: .cpp, .c, .h, .hpp, .cc

Output can be printed to the console, or saved as JSON and/or HTML collections.

Usage Examples:
  # Print structure tree to console (pretty-printed)
  python -m inspect4cpp.cli.structure_tree_cli ./project --pretty

  # Save as JSON and HTML to default 'outputs/' directory
  python -m inspect4cpp.cli.structure_tree_cli ./project --output-json --output-html

  # Include hidden files
  python -m inspect4cpp.cli.structure_tree_cli ./project --include-hidden

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.structure_tree_cli ./project \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click

from inspect4cpp.analyzers.structure_tree import build_directory_tree
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(
    name="structure-tree",
    help="Generate a directory structure tree from a C/C++ project.",
)
@click.argument(
    "path", type=click.Path(exists=True, file_okay=False), metavar="DIRECTORY"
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
    "--include-hidden",
    is_flag=True,
    default=False,
    help="Include hidden files and folders in the structure.",
)
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Directory to write JSON/HTML outputs when file flags are used.",
)
def cli(path, output_json, output_html, pretty, include_hidden, out_dir):
    """
    Main entry point for structure_tree CLI.

    - Scans DIRECTORY, optionally including hidden items.
    - Builds nested tree of allowed extensions.
    - Outputs the tree in JSON and/or HTML, or prints to console.
    """
    click.echo(f"[INFO] Scanning directory tree from: {path}")

    # 1) Build the directory tree
    try:
        tree = build_directory_tree(
            path=path,
            ignore_hidden=not include_hidden,
            allowed_exts=(".cpp", ".c", ".h", ".hpp", ".cc"),
        )
    except Exception as e:
        click.secho(f"[ERROR] Failed to build structure tree: {e}", fg="red")
        raise click.Abort()

    # 2) Prepare output directory if writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 3) JSON report handling
    if output_json:
        json_path = os.path.join(out_dir, "tree.json")
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(tree, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 4) HTML report handling
    if output_html:
        html_path = os.path.join(out_dir, "tree.html")
        json_output_to_html(tree, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 5) Console output: print JSON when no file outputs or when --pretty
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(tree, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
