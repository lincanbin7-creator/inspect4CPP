#!/usr/bin/env python3
"""
ast_parser_cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

Features:
  - Parse a single C++ source file or all files within a directory.
  - Supply custom Clang compilation arguments (e.g., -std=c++17, -Iinclude).
  - Run in "check-only" mode to verify parse success without additional output.
  - Display verbose diagnostics (warnings and errors) during parsing.
  - Render the AST node hierarchy to the console.
  - Filter AST by node kinds (e.g., function, class, struct).
  - Serialize parse results to pretty-printed JSON (excludes raw AST objects).
  - Automatically writes AST output to outputs/<filename>_ast.txt when --show-ast is enabled.

Usage examples:

  # Parse a single file and view diagnostics
  python -m inspect4cpp.cli.ast_parser_cli tests/example.cpp --verbose

  # Parse all files in a directory with C++17 standard and output JSON
  python -m inspect4cpp.cli.ast_parser_cli tests/ -a -std=c++17 -o results.json

  # Print only function and class declarations
  python -m inspect4cpp.cli.ast_parser_cli tests/ --show-ast --filter-kind=function,class

  # Check-only mode (no AST or diagnostics printed)
  python -m inspect4cpp.cli.ast_parser_cli tests/example.cpp --check-only

"""
import os
import json
import click
from clang.cindex import CursorKind

from inspect4cpp.analyzers.ast_parser import (
    parse_cpp_file,
    parse_multiple_cpp_files,
    print_ast
)
from inspect4cpp.utils.file_utils import collect_cpp_files

KIND_MAP = {
    "function": CursorKind.FUNCTION_DECL,
    "class": CursorKind.CLASS_DECL,
    "struct": CursorKind.STRUCT_DECL,
    "var": CursorKind.VAR_DECL,
    "enum": CursorKind.ENUM_DECL,
}

def parse_filter_kinds(kind_str):
    if not kind_str:
        return None
    parts = [k.strip().lower() for k in kind_str.split(",")]
    return {KIND_MAP[k] for k in parts if k in KIND_MAP}

@click.command(
    name="ast_parser",
    help=(
        "Parse C++ source files and optionally display diagnostics or AST. "
        "Outputs JSON with keys: success, diagnostics, filepath. "
        "Use --filter-kind=function,class to restrict AST output types."
    )
)
@click.argument(
    "path",
    type=click.Path(exists=True, dir_okay=True, file_okay=True),
    metavar="PATH"
)
@click.option(
    "-a", "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help=(
        "Clang compilation argument (e.g. '-std=c++17', '-Iinclude'). "
        "Repeat to pass multiple flags."
    )
)
@click.option(
    "--check-only",
    is_flag=True,
    help="Only verify parsing success; skip diagnostics and AST output."
)
@click.option(
    "--verbose",
    is_flag=True,
    help="Show parsing diagnostics (warnings and errors)."
)
@click.option(
    "--show-ast",
    is_flag=True,
    help="Print AST node hierarchy for each file. Also saves to outputs/<file>_ast.txt."
)
@click.option(
    "-o", "--output",
    type=click.Path(),
    metavar="FILE",
    help="Write JSON results to FILE. If omitted, prints to stdout."
)
@click.option(
    "--max-depth",
    type=int,
    default=None,
    help="Maximum depth for AST display when using --show-ast."
)
@click.option(
    "--filter-kind",
    type=str,
    metavar="KINDS",
    help=(
        "Comma-separated list of AST node kinds to show in --show-ast mode. "
        "Supported: function, class, struct, var, enum"
    )
)
def ast_cli(path, clang_arg, check_only, verbose, show_ast, output, max_depth, filter_kind):
    """
    Entry point for the ast-parser CLI.

    PATH is a source file or directory to be parsed.
    """
    if os.path.isdir(path):
        try:
            filepaths = collect_cpp_files(path)
        except ValueError as e:
            click.secho(f"[ERROR] {e}", fg="red")
            raise click.Abort()
    else:
        filepaths = [path]

    clang_args = list(clang_arg) if clang_arg else None
    filter_kinds = parse_filter_kinds(filter_kind)

    def simplify_result(res):
        return {
            "success": res.get("success", False),
            "diagnostics": res.get("diagnostics", []),
            "filepath": res.get("filepath", "")
        }

    if len(filepaths) == 1:
        click.echo(f"Parsing: {filepaths[0]}")
        res = parse_cpp_file(
            filepath=filepaths[0],
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False  # We handle printing manually
        )
        if show_ast and res.get("tu"):
            basename = os.path.splitext(os.path.basename(filepaths[0]))[0]
            ast_output_path = os.path.join("outputs", f"{basename}_ast.txt")
            os.makedirs("outputs", exist_ok=True)
            with open(ast_output_path, "w", encoding="utf-8") as f:
                print_ast(res["tu"].cursor, max_depth=max_depth, filter_kinds=filter_kinds, output=f)
            click.secho(f"[INFO] AST written to {ast_output_path}", fg="green")
        results = simplify_result(res)
    else:
        click.echo(f"Parsing {len(filepaths)} files in '{path}'...")
        batch = parse_multiple_cpp_files(
            filepaths=filepaths,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False
        )
        results = {fp: simplify_result(r) for fp, r in batch.items()}

    json_output = json.dumps(results, indent=2, ensure_ascii=False)

    if output:
        os.makedirs(os.path.dirname(output) or '.', exist_ok=True)
        with open(output, 'w', encoding='utf-8') as f:
            f.write(json_output)
        click.secho(f"[INFO] JSON written to {output}", fg="green")
    else:
        click.echo(json_output)

if __name__ == "__main__":
    ast_cli()