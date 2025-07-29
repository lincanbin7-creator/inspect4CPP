"""
ast_parser_cli.py

Command-line interface for extracting structured AST data from C++ source files using libclang.

This CLI tool is part of inspect4C++ and enables:
- Parsing of a single C++ source file or a directory of files.
- Support for custom Clang compilation arguments (e.g. -std=c++17, -Iinclude).
- Filtering AST nodes by kind (e.g. function, class, var, struct).
- Limiting maximum tree depth for the AST.
- Output options:
  - **Console**: Pretty-print AST JSON to stdout with `--pretty`, or minimal JSON by default.
  - **JSON**: Save structured AST to JSON file (`--output-json`).
  - **HTML**: Generate browsable HTML report from JSON (`--output-html`).

Usage Examples:

  # Parse a single file and pretty-print to console
  python -m inspect4cpp.cli.ast_parser_cli example.cpp --pretty

  # Parse a directory and save both JSON and HTML
  python -m inspect4cpp.cli.ast_parser_cli src/ \
      --output-json --output-html

  # Apply filter to only include functions and classes
  python -m inspect4cpp.cli.ast_parser_cli main.cpp \
      --filter-kind=function,class --pretty

  # Save output to a custom directory
  python -m inspect4cpp.cli.ast_parser_cli project/ \
      --output-json --output-html --out-dir=ast_reports

  # Output file naming conventions:
  #   Directory mode: <out_dir>/ast.json, <out_dir>/ast.html
  #   File mode:      <out_dir>/<basename>_ast.json, <out_dir>/<basename>_ast.html
"""

import os
import json
import click
from clang.cindex import CursorKind

from inspect4cpp.analyzers.ast_parser import parse_cpp_file, extract_ast_summary
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html

# Supported AST node kinds
KIND_MAP = {
    "function": CursorKind.FUNCTION_DECL,
    "class": CursorKind.CLASS_DECL,
    "struct": CursorKind.STRUCT_DECL,
    "var": CursorKind.VAR_DECL,
    "enum": CursorKind.ENUM_DECL,
}


def parse_filter_kinds(kind_str):
    """
    Convert comma-separated kind names into a set of CursorKind enums.
    """
    if not kind_str:
        return None
    parts = [k.strip().lower() for k in kind_str.split(",")]
    return {KIND_MAP[k] for k in parts if k in KIND_MAP}


@click.command()
@click.argument(
    "path", type=click.Path(exists=True, dir_okay=True, file_okay=True), metavar="PATH"
)
@click.option(
    "--clang-arg", "-a", multiple=True, help="Custom clang argument (repeatable)."
)
@click.option(
    "--check-only", is_flag=True, help="Only verify parsing success; suppress output."
)
@click.option("--verbose", is_flag=True, help="Show Clang diagnostics.")
@click.option(
    "--filter-kind",
    type=str,
    help="Comma-separated kinds to include (e.g. function,class).",
)
@click.option("--output-json", is_flag=True, help="Save structured AST as JSON.")
@click.option(
    "--output-html", is_flag=True, help="Save HTML version of AST (from JSON)."
)
@click.option("--pretty", is_flag=True, help="Pretty-print AST JSON to console.")
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Output directory.",
)
@click.option(
    "--max-depth", type=int, default=None, help="Limit recursion depth in AST."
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
    Analyze and extract AST from C++ source file(s) at PATH.

    Depending on flags, the result can be printed to console or saved as JSON/HTML.
    """
    is_dir = os.path.isdir(path)
    filepaths = collect_cpp_files(path) if is_dir else [path]

    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    clang_args = list(clang_arg) if clang_arg else None
    kinds = parse_filter_kinds(filter_kind)

    for fp in filepaths:
        res = parse_cpp_file(
            fp,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False,
        )
        tu = res.get("tu")

        if not tu:
            click.secho(f"[ERROR] Failed to parse {fp}", fg="red")
            continue

        if check_only:
            continue

        filename = os.path.basename(fp)
        base = os.path.splitext(filename)[0]

        # Optional verbose diagnostics
        if verbose:
            for diag in res.get("diagnostics", []):
                click.echo(f"[DIAG] {diag}")

        # Extract AST summary
        summary = extract_ast_summary(tu.cursor, kinds=kinds, max_depth=max_depth)
        json_summary = {filename: summary}

        # Print to console
        if pretty or (not output_json and not output_html):
            click.echo(json.dumps(json_summary, indent=2 if pretty else None))

        # Write JSON file
        if output_json:
            json_path = os.path.join(
                out_dir, f"{'ast' if is_dir else base + '_ast'}.json"
            )
            with open(json_path, "w", encoding="utf-8") as jf:
                json.dump(json_summary, jf, indent=2 if pretty else None)
            click.secho(f"[INFO] AST JSON written to: {json_path}", fg="green")

        # Write HTML file
        if output_html:
            html_path = os.path.join(
                out_dir, f"{'ast' if is_dir else base + '_ast'}.html"
            )
            json_output_to_html(json_summary, output_path=html_path)
            click.secho(f"[INFO] AST HTML written to: {html_path}", fg="green")


if __name__ == "__main__":
    cli()
