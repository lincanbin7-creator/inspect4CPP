"""
ast_parser_cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

This CLI provides the following capabilities:

  - Parse a single C++ source file or all files within a directory.
  - Supply custom Clang compilation arguments (e.g., -std=c++17, -Iinclude).
  - Run in "check-only" mode to verify parse success without additional output.
  - Display verbose diagnostics (warnings and errors) during parsing.
  - Render the AST node hierarchy to the console.
  - Serialize parse results or AST to pretty-printed JSON, either to stdout or a file.

Usage examples:

  # Parse a single file and view diagnostics
  python ast_parser_cli.py ast-parser src/main.cpp --verbose

  # Parse all files in a directory with C++17 standard and output JSON
  python ast_parser_cli.py ast-parser src/ -a -std=c++17 -o results.json

  # Check-only mode (no AST or diagnostics printed)
  python ast_parser_cli.py ast-parser src/module.cpp --check-only

  # Print AST for each file
  python ast_parser_cli.py ast-parser src/ --show-ast

"""
import os
import json
import click

from inspect4cpp.analyzers.ast_parser import (
    parse_cpp_file,
    parse_multiple_cpp_files,
    print_ast
)
from inspect4cpp.utils.file_utils import collect_cpp_files

@click.command(
    name="ast-parser",
    help=(
        "Parse C++ source files and optionally display diagnostics or the AST. "
        "Supports single-file or directory input, custom Clang flags, "
        "and JSON output."
    )
)
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=True, dir_okay=True),
    metavar="PATH",
    required=True,
    help="Path to a C++ source file or a directory containing C++ files."
)
@click.option(
    "-a", "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help=(
        "Clang compilation argument (e.g. '-std=c++17', '-Iinclude'). "
        "Provide this option multiple times to include multiple flags."
    )
)
@click.option(
    "--check-only",
    is_flag=True,
    help=(
        "Validate that parsing succeeds without printing diagnostics or AST. "
        "Useful for integration or CI checks."
    )
)
@click.option(
    "--verbose",
    is_flag=True,
    help="Show full parsing diagnostics, including warnings and errors."
)
@click.option(
    "--show-ast",
    is_flag=True,
    help=(
        "Print the AST node hierarchy for each parsed file. "
        "Use with caution on large codebases as output can be extensive."
    )
)
@click.option(
    "-o", "--output",
    type=click.Path(),
    metavar="JSON_FILE",
    help=(
        "Write results in pretty-printed JSON format to JSON_FILE. "
        "If not provided, JSON is printed to stdout."
    )
)
def ast_cli(path, clang_arg, check_only, verbose, show_ast, output):
    """
    Entry point for the AST parser CLI.

    Parameters:
        path (str): A file path or directory containing C++ source files.
        clang_arg (tuple[str]): Zero or more compilation flags passed to Clang.
        check_only (bool): If True, only verifies parse success.
        verbose (bool): If True, prints parsing diagnostics.
        show_ast (bool): If True, prints the AST node tree.
        output (str): Optional path to save JSON output.

    Behavior:
      - When a single file is provided, only that file is parsed.
      - When a directory is provided, all .cpp/.cc/.cxx files are collected and parsed.
      - Results include 'success', 'diagnostics', and the AST (if requested).
    """
    # Resolve target files
    if os.path.isdir(path):
        try:
            filepaths = collect_cpp_files(path)
        except ValueError as e:
            click.secho(f"[ERROR] {e}", fg="red")
            return
    else:
        filepaths = [path]

    # Prepare Clang flags
    clang_args = list(clang_arg) if clang_arg else None

    # Execute parsing
    if len(filepaths) == 1:
        filepath = filepaths[0]
        click.echo(f"Parsing file: {filepath}")
        result = parse_cpp_file(
            filepath=filepath,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=show_ast
        )
    else:
        click.echo(f"Parsing {len(filepaths)} files under '{path}'...")
        result = parse_multiple_cpp_files(
            filepaths=filepaths,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=show_ast
        )

    # Convert to JSON
    json_output = json.dumps(result, indent=2, ensure_ascii=False)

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