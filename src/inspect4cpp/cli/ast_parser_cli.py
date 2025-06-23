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
  - Serialize parse results to pretty-printed JSON (excludes raw AST objects).

Usage examples:

  # Parse a single file and view diagnostics
  python -m inspect4cpp.cli.ast_parser_cli tests/example.cpp --verbose

  # Parse all files in a directory with C++17 standard and output JSON
  python -m inspect4cpp.cli.ast_parser_cli tests/ -a -std=c++17 -o results.json

  # Check-only mode (no AST or diagnostics printed)
  python -m inspect4cpp.cli.ast_parser_cli tests/example.cpp --check-only

  # Print AST for each file
  python -m inspect4cpp.cli.ast_parser_cli tests/ --show-ast

"""
import os
import json
import click

from inspect4cpp.analyzers.ast_parser import (
    parse_cpp_file,
    parse_multiple_cpp_files
)
from inspect4cpp.analyzers.ast_parser import print_ast
from inspect4cpp.utils.file_utils import collect_cpp_files

@click.command(
    name="ast-parser",
    help=(
        "Parse C++ source files and optionally display diagnostics or AST. "
        "Outputs JSON with keys: success, diagnostics, filepath."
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
    help="Print AST node hierarchy for each file."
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
    "--filter-functions",
    is_flag=True,
    help="When using --show-ast, only display function declarations."
)
def ast_cli(path, clang_arg, check_only, verbose, show_ast, output, max_depth, filter_functions):
    """
    Entry point for the ast-parser CLI.

    Args:
        path (str): File or directory to parse.
        clang_arg (tuple[str]): Flags for Clang compilation.
        check_only (bool): If True, only checks parse success.
        verbose (bool): If True, prints diagnostics.
        show_ast (bool): If True, prints AST structure.
        output (str): Optional JSON output file path.
        max_depth (int): Max AST depth when printing.
        filter_functions (bool): If True, AST shows only functions.
    """
    # Resolve input files
    if os.path.isdir(path):
        try:
            filepaths = collect_cpp_files(path)
        except ValueError as e:
            click.secho(f"[ERROR] {e}", fg="red")
            raise click.Abort()
    else:
        filepaths = [path]

    clang_args = list(clang_arg) if clang_arg else None

    def simplify_result(res):
        # Remove non-serializable AST and TranslationUnit objects
        return {
            "success": res.get("success", False),
            "diagnostics": res.get("diagnostics", []),
            "filepath": res.get("filepath", "")
        }

    # Process files
    if len(filepaths) == 1:
        click.echo(f"Parsing: {filepaths[0]}")
        res = parse_cpp_file(
            filepath=filepaths[0],
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=show_ast
        )
        # Optionally display AST
        if show_ast and res.get("tu"):
            print_ast(res["tu"].cursor, max_depth=max_depth,
                      filter_kinds={None},
                      filter_functions=filter_functions)
        results = simplify_result(res)
    else:
        click.echo(f"Parsing {len(filepaths)} files in '{path}'...")
        batch = parse_multiple_cpp_files(
            filepaths=filepaths,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=show_ast
        )
        results = {fp: simplify_result(r) for fp, r in batch.items()}

    # Serialize results
    json_output = json.dumps(results, indent=2, ensure_ascii=False)

    # Output or save
    if output:
        os.makedirs(os.path.dirname(output) or '.', exist_ok=True)
        with open(output, 'w', encoding='utf-8') as f:
            f.write(json_output)
        click.secho(f"[INFO] JSON written to {output}", fg="green")
    else:
        click.echo(json_output)

if __name__ == "__main__":
    ast_cli()