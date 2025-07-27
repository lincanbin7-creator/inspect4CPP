"""
ast_parser_cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

Features:
- Parse a single C++ source file or all C++ files in a directory.
- Accept custom Clang compilation arguments (e.g., -std=c++17, -Iinclude).
- Support a check-only mode that validates parse success silently.
- Print verbose Clang diagnostics (errors and warnings).
- Render the AST node hierarchy in the terminal or save to a text file.
- Filter displayed AST nodes by specific kinds (function, class, struct, etc.).
- Output parsing results in structured, pretty-printed JSON.
- Automatically saves AST to `outputs/<filename>_ast.txt` when --show-ast is used.

Usage Examples:
  # Parse a file and print diagnostics
  python -m inspect4cpp.cli.ast_parser_cli tests/example.cpp --verbose

  # Parse all C++ files in a directory with -std=c++17 and save JSON results
  python -m inspect4cpp.cli.ast_parser_cli tests/ -a -std=c++17 -o results.json

  # Show only function and class nodes from the AST
  python -m inspect4cpp.cli.ast_parser_cli tests/ --show-ast --filter-kind=function,class

  # Run in check-only mode (no output printed)
  python -m inspect4cpp.cli.ast_parser_cli tests/example.cpp --check-only
"""

import os
import json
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

    Args:
        kind_str (str): Comma-separated kind names (case-insensitive)

    Returns:
        set[CursorKind] or None: Set of valid kinds or None if input is empty
    """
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
    "--show-ast",
    is_flag=True,
    help="Print AST node hierarchy to terminal and save to outputs/<file>_ast.txt.",
)
@click.option(
    "-o",
    "--output",
    type=click.Path(),
    metavar="FILE",
    help="Write JSON results to FILE. If omitted, prints to stdout.",
)
@click.option(
    "--max-depth",
    type=int,
    default=None,
    help="Maximum recursion depth when printing AST (for --show-ast).",
)
@click.option(
    "--filter-kind",
    type=str,
    metavar="KINDS",
    help="Comma-separated AST node kinds to display (e.g., function,class,struct).",
)
def cli(path, clang_arg, check_only, verbose, show_ast, output, max_depth, filter_kind):
    """
    CLI entry point.

    PATH is either a C++ source file or a directory containing C++ files.
    """
    # Collect file(s) to be parsed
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
        """Extracts essential fields from parse result for JSON output."""
        return {
            "success": res.get("success", False),
            "diagnostics": res.get("diagnostics", []),
            "filepath": res.get("filepath", ""),
        }

    # Process a single file
    if len(filepaths) == 1:
        click.echo(f"Parsing: {filepaths[0]}")
        res = parse_cpp_file(
            filepath=filepaths[0],
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False,
        )

        # Optionally render and save AST
        if show_ast and res.get("tu"):
            basename = os.path.splitext(os.path.basename(filepaths[0]))[0]
            ast_output_path = os.path.join("outputs", f"{basename}_ast.txt")
            os.makedirs("outputs", exist_ok=True)
            with open(ast_output_path, "w", encoding="utf-8") as f:
                print_ast(
                    res["tu"].cursor,
                    max_depth=max_depth,
                    filter_kinds=filter_kinds,
                    output=f,
                )
            click.secho(f"[INFO] AST written to {ast_output_path}", fg="green")

        results = simplify_result(res)

    # Batch parse multiple files
    else:
        click.echo(f"Parsing {len(filepaths)} files in '{path}'...")
        batch = parse_multiple_cpp_files(
            filepaths=filepaths,
            clang_args=clang_args,
            check_only=check_only,
            verbose=verbose,
            show_ast=False,
        )
        results = {fp: simplify_result(r) for fp, r in batch.items()}

    # Emit results (to file or stdout)
    json_output = json.dumps(results, indent=2, ensure_ascii=False)

    if output:
        os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
        with open(output, "w", encoding="utf-8") as f:
            f.write(json_output)
        click.secho(f"[INFO] JSON written to {output}", fg="green")
    else:
        click.echo(json_output)


if __name__ == "__main__":
    cli()
