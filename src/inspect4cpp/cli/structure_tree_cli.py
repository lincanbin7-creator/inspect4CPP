import os
import json
import click

from inspect4cpp.utils.structure_tree import build_directory_tree
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(name="structure-tree")
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False),
    metavar="DIRECTORY"
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    help="Optional: path to save directory structure as JSON."
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    help="Optional: path to save directory structure as HTML."
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON output to console or file."
)
@click.option(
    "--include-hidden",
    is_flag=True,
    default=False,
    help="Include hidden files and folders in the structure."
)
def cli(path, output_json, output_html, pretty, include_hidden):
    """
    Generate and export a C/C++ directory structure tree rooted at DIRECTORY.

    By default, this tool includes only C/C++ source/header files (.cpp, .c, .h, etc.),
    and excludes hidden files and folders unless --include-hidden is set.

    Example usage:

        python -m inspect4cpp.cli.structure_tree_cli ./my_project --pretty --output-json out.json
    """
    click.echo(f"[INFO] Scanning directory tree from: {path}")

    try:
        tree = build_directory_tree(
            path=path,
            ignore_hidden=not include_hidden,
            allowed_exts=(".cpp", ".h", ".hpp", ".c", ".cc")
        )
    except Exception as e:
        click.secho(f"[ERROR] Failed to build structure tree: {e}", fg="red")
        raise click.Abort()

    # Write JSON if requested
    if output_json:
        try:
            os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
            with open(output_json, "w", encoding="utf-8") as f:
                json.dump(tree, f, indent=2 if pretty else None)
            click.echo(f"[INFO] JSON output saved to: {output_json}")
        except Exception as e:
            click.secho(f"[ERROR] Could not write JSON file: {e}", fg="red")

    # Write HTML if requested
    if output_html:
        try:
            json_output_to_html(tree, output_path=output_html)
            click.echo(f"[INFO] HTML output saved to: {output_html}")
        except Exception as e:
            click.secho(f"[ERROR] Could not write HTML file: {e}", fg="red")

    # Print to console if requested or no output path
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(tree, indent=2 if pretty else None, ensure_ascii=False))

if __name__ == "__main__":
    cli()