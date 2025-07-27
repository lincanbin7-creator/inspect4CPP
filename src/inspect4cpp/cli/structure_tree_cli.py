"""
structure_tree_cli.py

Command-line interface for generating a directory tree structure from a C/C++ project directory.

This tool builds a nested tree representation of the file layout, filtered by extension
and optionally including hidden files/folders.

Supported extensions: .cpp, .c, .h, .hpp, .cc

Output formats:
- JSON (for automation or further processing)
- HTML (visual structure view)

Usage Examples:
  # Print structure tree to console (pretty-printed)
  python -m inspect4cpp.cli.structure_tree_cli ./project --pretty

  # Save as JSON and HTML
  python -m inspect4cpp.cli.structure_tree_cli ./project --output-json out/tree.json --output-html out/tree.html

  # Include hidden files
  python -m inspect4cpp.cli.structure_tree_cli ./project --include-hidden
"""

import os
import json
import click

from inspect4cpp.utils.structure_tree import build_directory_tree
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(
    name="structure-tree",
    help="Generate a directory structure tree from a C/C++ project.",
)
@click.argument(
    "path", type=click.Path(exists=True, file_okay=False), metavar="DIRECTORY"
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    help="Optional: path to save directory structure as JSON.",
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    help="Optional: path to save directory structure as HTML.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON output to console or file.",
)
@click.option(
    "--include-hidden",
    is_flag=True,
    default=False,
    help="Include hidden files and folders in the structure.",
)
def cli(path, output_json, output_html, pretty, include_hidden):
    """
    Generate a C/C++ directory tree rooted at DIRECTORY.

    Options:
        --output-json     Save structure to a JSON file
        --output-html     Save structure to an HTML report
        --pretty          Pretty-print JSON (to console or file)
        --include-hidden  Include hidden files and directories

    If no output path is specified, the tree is printed to the console.
    """
    click.echo(f"[INFO] Scanning directory tree from: {path}")

    try:
        tree = build_directory_tree(
            path=path,
            ignore_hidden=not include_hidden,
            allowed_exts=(".cpp", ".c", ".h", ".hpp", ".cc"),
        )
    except Exception as e:
        click.secho(f"[ERROR] Failed to build structure tree: {e}", fg="red")
        raise click.Abort()

    # Write to JSON
    if output_json:
        try:
            os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
            with open(output_json, "w", encoding="utf-8") as f:
                json.dump(tree, f, indent=2 if pretty else None, ensure_ascii=False)
            click.secho(f"[INFO] JSON output saved to: {output_json}", fg="green")
        except Exception as e:
            click.secho(f"[ERROR] Failed to write JSON file: {e}", fg="red")

    # Write to HTML
    if output_html:
        try:
            os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
            json_output_to_html(tree, output_path=output_html)
            click.secho(f"[INFO] HTML output saved to: {output_html}", fg="green")
        except Exception as e:
            click.secho(f"[ERROR] Failed to write HTML file: {e}", fg="red")

    # Print to console if needed
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(tree, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
