"""
ast_parser_cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

Features:
- Parse a single C++ source file or all C++ files in a directory.
- Accept custom Clang compilation arguments (e.g., -std=c++17, -Iinclude).
- Support a check-only mode that validates parse success silently.
- Print verbose Clang diagnostics (warnings and errors).
- Render the AST node hierarchy in the terminal by default.
- Filter displayed AST nodes by specific kinds (function, class, struct, etc.).
- Optionally save AST to text files with --save-ast (default directory: outputs/ or user-specified).

Usage Examples:
  # Parse a single file (PATH argument)
  python -m inspect4cpp.cli.ast_parser_cli example.cpp

  # Add custom Clang compiler flags (--clang-arg)
  python -m inspect4cpp.cli.ast_parser_cli src/ --clang-arg=-std=c++17 --clang-arg=-Iinclude

  # Only check parsing without showing AST (--check-only)
  python -m inspect4cpp.cli.ast_parser_cli example.cpp --check-only

  # Show diagnostics in detail (--verbose)
  python -m inspect4cpp.cli.ast_parser_cli example.cpp --verbose

  # Filter AST nodes by kind (--filter-kind)
  python -m inspect4cpp.cli.ast_parser_cli example.cpp --filter-kind=function,class

  # Save AST to files (--save-ast)
  python -m inspect4cpp.cli.ast_parser_cli src/ --save-ast

  # Specify AST output directory (--ast-dir)
  python -m inspect4cpp.cli.ast_parser_cli src/ --save-ast --ast-dir=my_asts

  # Limit AST printing depth (--max-depth)
  python -m inspect4cpp.cli.ast_parser_cli example.cpp --max-depth=3

"""

import os
import click
from clang.cindex import CursorKind

from inspect4cpp.analyzers.ast_parser import (
    parse_cpp_file,
    parse_multiple_cpp_files,
    print_ast,
)
from inspect4cpp.utils.file_utils import collect_cpp_files

# Maps string identifiers to libclang CursorKind enum members.
KIND_MAP = {
    "function": CursorKind.FUNCTION_DECL,
    "class": CursorKind.CLASS_DECL,
    "struct": CursorKind.STRUCT_DECL,
    "var": CursorKind.VAR_DECL,
    "enum": CursorKind.ENUM_DECL,
}


def parse_filter_kinds(kind_str):
    """
    Parse a comma-separated string of kind names (e.g. "function,class")
    into a set of CursorKind enums.
    """
    if not kind_str:
        return None
    parts = [k.strip().lower() for k in kind_str.split(",")]
    return {KIND_MAP[k] for k in parts if k in KIND_MAP}


@click.command(
    name="ast_parser",
    help=(
        "Parse C++ source files, display diagnostics, and render AST in terminal. "
        "Use --save-ast to write AST to files."
    ),
)
@click.argument(
    "path", type=click.Path(exists=True, dir_okay=True, file_okay=True), metavar="PATH"
)
@click.option(
    "-a",
    "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help="Clang compilation argument (e.g. '-std=c++17', '-Iinclude'). Repeatable.",
)
@click.option(
    "--check-only",
    is_flag=True,
    help="Only verify parsing success; suppress diagnostics and AST output.",
)
@click.option(
    "--verbose", is_flag=True, help="Show parsing diagnostics (warnings and errors)."
)
@click.option(
    "--filter-kind",
    type=str,
    metavar="KINDS",
    help="Comma-separated AST node kinds to display (e.g., function,class,struct).",
)
@click.option(
    "--save-ast",
    is_flag=True,
    help="Save ASTs to text files under --ast-dir (default: outputs/).",
)
@click.option(
    "--ast-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Directory to save AST files when --save-ast is used.",
)
@click.option(
    "--max-depth",
    type=int,
    default=None,
    help="Maximum recursion depth when printing AST.",
)
def cli(
    path, clang_arg, check_only, verbose, filter_kind, save_ast, ast_dir, max_depth
):
    """
    CLI entry point.

    PATH is either a C++ source file or a directory containing C++ files.
    """
    # Collect file(s)
    if os.path.isdir(path):
        try:
            filepaths = collect_cpp_files(path)
        except ValueError as e:
            click.secho(f"[ERROR] {e}", fg="red")
            raise click.Abort()
    else:
        filepaths = [path]

    clang_args = list(clang_arg) if clang_arg else None
    kinds = parse_filter_kinds(filter_kind)

    # Ensure AST save directory exists if requested
    if save_ast:
        os.makedirs(ast_dir, exist_ok=True)

    def process_file(fp):
        res = parse_cpp_file(
            filepath=fp,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False,
        )
        tu = res.get("tu")
        # If not saving AST, print to terminal
        if not save_ast:
            click.echo(f"Parsing: {fp}")
            # Print diagnostics only in verbose mode
            if verbose:
                for diag in res.get("diagnostics", []):
                    click.echo(f"[DIAG] {diag}")
            # Always print AST unless in check-only
            if not check_only and tu:
                click.echo("--- AST ---")
                print_ast(tu.cursor, max_depth=max_depth, filter_kinds=kinds)
                click.echo("--- End AST ---")
        # Save AST if requested (no terminal output) (no terminal output)
        if save_ast and tu:
            os.makedirs(ast_dir, exist_ok=True)
            base = os.path.splitext(os.path.basename(fp))[0]
            out_path = os.path.join(ast_dir, f"{base}_ast.txt")
            with open(out_path, "w", encoding="utf-8") as f:
                print_ast(tu.cursor, max_depth=max_depth, filter_kinds=kinds, output=f)
            click.secho(f"[INFO] AST written to {out_path}", fg="green")
        return res

    # Single or multi-file processing
    if len(filepaths) == 1:
        process_file(filepaths[0])
    else:
        click.echo(f"Parsing {len(filepaths)} files in '{path}'...")
        for fp in filepaths:
            process_file(fp)


if __name__ == "__main__":
    cli()
