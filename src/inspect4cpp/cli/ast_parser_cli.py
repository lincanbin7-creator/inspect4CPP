"""
ast_parser_cli.py

Command-line interface for parsing and analyzing C++ source files using libclang,
now outputs AST in structured JSON format.

Features:
- **Source discovery**: Accepts a single file or a directory; recursively finds all
  C++ source files when given a directory.
- **AST construction**: Parses translation units using libclang and traverses
  the AST to build a structured representation of nodes (functions, classes, etc.).
- **Flexible output**:
  - **Console**: Pretty-print JSON to stdout with `--pretty` or default
    minimal JSON when no file output requested.
  - **JSON**: Save structured AST to a default or specified directory.
  - **HTML**: Generate a browsable HTML report from the AST JSON.

Usage Examples:

  # Parse a file and pretty-print the AST to console
  python -m inspect4cpp.cli.ast_parser_cli example.cpp --pretty

  # Save AST JSON and HTML reports to default 'outputs/' directory
  python -m inspect4cpp.cli.ast_parser_cli src/ \
      --output-json --output-html

  # Parse a single file and print diagnostics
  python -m inspect4cpp.cli.ast_parser_cli main.cpp --verbose

  # Filter AST by kinds and pretty-print
  python -m inspect4cpp.cli.ast_parser_cli src/ \
      --filter-kind=function,class --pretty

  # Save outputs to a custom folder 'reports'
  python -m inspect4cpp.cli.ast_parser_cli src/ \
      --output-json --output-html --out-dir=reports

  # Output file naming conventions:
  #   Directory mode: <out_dir>/ast.json, <out_dir>/ast.html
  #   File mode:      <out_dir>/<basename>_ast.json, <out_dir>/<basename>_ast.html
"""

import os
import json
import click
from clang.cindex import CursorKind

from inspect4cpp.analyzers.ast_parser import (
    parse_cpp_file,
    extract_ast_json,
)
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


# Mapping of user-friendly string kinds to Clang CursorKind enums
KIND_MAP = {
    "function": CursorKind.FUNCTION_DECL,
    "class": CursorKind.CLASS_DECL,
    "struct": CursorKind.STRUCT_DECL,
    "var": CursorKind.VAR_DECL,
    "enum": CursorKind.ENUM_DECL,
}


def parse_filter_kinds(kind_str):
    """
    Convert a comma-separated kind string (e.g., "function,class")
    into a set of CursorKind enums for filtering.
    """
    if not kind_str:
        return None
    parts = [k.strip().lower() for k in kind_str.split(",")]
    return {KIND_MAP[k] for k in parts if k in KIND_MAP}


@click.command()
@click.argument("path", type=click.Path(exists=True, readable=True), metavar="PATH")
@click.option(
    "-a",
    "--clang-arg",
    multiple=True,
    help="Clang compilation arguments like '-std=c++17', '-Iinclude'. Repeatable.",
)
@click.option("--check-only", is_flag=True, help="Only verify parsing success.")
@click.option("--verbose", is_flag=True, help="Show parsing diagnostics.")
@click.option(
    "--filter-kind",
    type=str,
    help="Comma-separated AST node kinds to include: function,class,struct,etc.",
)
@click.option("--output-json", is_flag=True, help="Write AST output as JSON file(s).")
@click.option("--output-html", is_flag=True, help="Generate HTML report from AST JSON.")
@click.option("--pretty", is_flag=True, help="Pretty-print AST JSON to stdout.")
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Output directory for JSON or HTML results.",
)
@click.option(
    "--max-depth",
    type=int,
    default=None,
    help="Limit depth of AST node traversal.",
)
def cli(
    path,
    clang_arg,
    check_only,
    verbose,
    filter_kind,
    output_json,
    output_html,
    pretty,
    out_dir,
    max_depth,
):
    """
    Parse C++ source files and output structured AST in JSON format.

    PATH can be a single C++ source file or a directory containing multiple files.
    """
    clang_args = list(clang_arg)
    filter_kinds = parse_filter_kinds(filter_kind)

    # Collect all C++ files from path
    if os.path.isdir(path):
        filepaths = collect_cpp_files(path)
    else:
        filepaths = [path]

    metadata = {}

    # Create output directory if necessary
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # Parse and extract ASTs
    for filepath in filepaths:
        result = parse_cpp_file(
            filepath=filepath,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False,
        )
        tu = result.get("tu")
        relpath = os.path.relpath(
            filepath, start=path if os.path.isdir(path) else os.path.dirname(filepath)
        )

        # Build JSON AST only if parsing succeeded and not in check-only mode
        if not check_only and tu:
            ast_data = extract_ast_json(
                tu.cursor, max_depth=max_depth, filter_kinds=filter_kinds
            )
            metadata[relpath] = ast_data

        # Show diagnostics if requested
        if verbose:
            for diag in result.get("diagnostics", []):
                click.echo(f"[DIAG] {diag}")

    click.echo(f"[INFO] Parsed {len(filepaths)} file(s) from: {path}")

    # Handle JSON file output
    if output_json:
        json_path = os.path.join(
            out_dir,
            (
                "ast.json"
                if os.path.isdir(path)
                else f"{os.path.splitext(os.path.basename(path))[0]}_ast.json"
            ),
        )
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(metadata, jf, indent=2 if pretty else None)
        click.echo(f"[INFO] JSON written to: {json_path}")

    # Handle HTML output
    if output_html:
        html_path = os.path.join(
            out_dir,
            (
                "ast.html"
                if os.path.isdir(path)
                else f"{os.path.splitext(os.path.basename(path))[0]}_ast.html"
            ),
        )
        json_output_to_html(metadata, output_path=html_path)
        click.echo(f"[INFO] HTML written to: {html_path}")

    # Default or pretty-print to console
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(metadata, indent=2 if pretty else None))


if __name__ == "__main__":
    cli()
