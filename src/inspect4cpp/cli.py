"""
cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

This script allows users to:
- Parse one or more C++ source files from a file or directory
- Optionally print diagnostics (warnings/errors)
- Optionally print AST (Abstract Syntax Tree) structure
- Filter AST output by type or maximum depth

Example usage:
    python cli.py main.cpp --verbose --show-ast --max-depth 3 --functions-only
    python cli.py ./src/ --show-ast --verbose
"""

import argparse
import os
from clang.cindex import CursorKind
from analyzers.ast_parser import (
    parse_cpp_file,
    parse_multiple_cpp_files,
    print_ast,
    collect_cpp_files
)


def main():
    """
    Entry point for the CLI tool.

    Parses command-line arguments and runs the C++ AST parser accordingly.
    Supports diagnostic output, AST printing, and function-level filtering.
    Handles both single-file and directory input.
    """
    parser = argparse.ArgumentParser(
        description="C++ AST Parser powered by libclang"
    )

    # Accept a path to a file or directory
    parser.add_argument(
        "path",
        help="Path to a C++ file or a directory containing .cpp files"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print diagnostic messages (warnings/errors)"
    )

    parser.add_argument(
        "--show-ast",
        action="store_true",
        help="Print the AST structure to the console"
    )

    parser.add_argument(
        "--max-depth",
        type=int,
        default=None,
        help="Maximum depth of AST to print (0 = translation unit)"
    )

    parser.add_argument(
        "--functions-only",
        action="store_true",
        help="Only print function declarations from the AST"
    )

    args = parser.parse_args()

    try:
        filepaths = collect_cpp_files(args.path)
    except ValueError as e:
        print(f"[ERROR] {e}")
        return

    # Filter AST kinds if requested
    filter_kinds = {CursorKind.FUNCTION_DECL} if args.functions_only else None

    # If just one file, use parse_cpp_file() and preserve old output style
    if len(filepaths) == 1:
        filepath = filepaths[0]
        print(f"Parsing single file: {filepath}")
        result = parse_cpp_file(
            filepath,
            verbose=args.verbose,
            show_ast=False  # AST printed below if needed
        )

        print("\n=== Parse Result ===")
        print(f"File: {filepath}")
        print("Status: Success" if result["success"] else "Failed")

        if not result["success"]:
            print("\nDiagnostics:")
            for d in result["diagnostics"]:
                print(" -", d)

        if args.show_ast and result["tu"]:
            print("\n=== AST ===")
            print_ast(
                result["tu"].cursor,
                max_depth=args.max_depth,
                filter_kinds=filter_kinds
            )
    else:
        # Multiple files → batch parsing
        parse_multiple_cpp_files(
            filepaths=filepaths,
            verbose=args.verbose,
            show_ast=args.show_ast,
            clang_args=["-std=c++17"]
        )


if __name__ == "__main__":
    main()