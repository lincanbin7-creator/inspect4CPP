"""
cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

This script allows users to:
- Parse a C++ file and get syntax diagnostics
- Optionally print the AST (Abstract Syntax Tree) structure
- Filter AST output by type or depth

Example usage:
    python cli.py main.cpp --verbose --show-ast --max-depth 3 --functions-only
"""

import argparse
import os
from clang.cindex import CursorKind
from analyzers.ast_parser import parse_cpp_file, print_ast


def main():
    """
    Entry point for the CLI tool.

    Parses command-line arguments and runs the C++ AST parser accordingly.
    Supports diagnostic output, AST printing, and function-level filtering.
    """
    parser = argparse.ArgumentParser(
        description="C++ AST Parser powered by Clang"
    )

    # Required: C++ source file to parse
    parser.add_argument(
        "file",
        help="Path to the C++ source file to be parsed (e.g., main.cpp)"
    )

    # Optional: show Clang diagnostics (warnings/errors)
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print diagnostic messages (warnings/errors)"
    )

    # Optional: print the AST structure
    parser.add_argument(
        "--show-ast",
        action="store_true",
        help="Print the AST structure to the console"
    )

    # Optional: limit how deep the AST is printed
    parser.add_argument(
        "--max-depth",
        type=int,
        default=None,
        help="Maximum depth of AST to print (0 = translation unit)"
    )

    # Optional: only show function declarations in AST
    parser.add_argument(
        "--functions-only",
        action="store_true",
        help="Only print function declarations from the AST"
    )

    args = parser.parse_args()
    filepath = args.file

    # Check file existence before parsing
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    # Parse the file and collect result
    result = parse_cpp_file(
        filepath,
        verbose=args.verbose,
        show_ast=False  # AST printing is handled below if requested
    )

    # Basic parse result status
    print("\n=== Parse Result ===")
    print(f"File: {filepath}")
    print("Status: Success" if result["success"] else "Failed")

    # Show diagnostics if parsing failed
    if not result["success"]:
        print("\nDiagnostics:")
        for d in result["diagnostics"]:
            print(" -", d)

    # If requested, print AST using optional depth and filter
    if args.show_ast and result["tu"]:
        print("\n=== AST ===")
        filter_kinds = (
            {CursorKind.FUNCTION_DECL} if args.functions_only else None
        )
        print_ast(
            result["tu"].cursor,
            max_depth=args.max_depth,
            filter_kinds=filter_kinds
        )


if __name__ == "__main__":
    main()