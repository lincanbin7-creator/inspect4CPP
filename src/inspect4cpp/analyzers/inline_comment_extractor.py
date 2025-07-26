"""
inline_comment_extractor.py
================================================================================

This module statically analyses C++ source files using Clang's AST to extract
inline documentation comments (e.g., Doxygen-style comments) associated with
declarations such as classes, structs, and functions.

It is designed for tooling that needs to capture developer-written docstrings
directly from source code, including metadata such as location, kind, and symbol name.

Features
--------
- Extracts raw doc comments (e.g., `///`, `/** */`) from:
    - Class and struct declarations
    - Free functions
    - Constructors and methods
- Returns structured output with type, name, location, and comment
- Supports relative or absolute source file locations
- Handles multiple source files with optional Clang arguments

Returned Structure
------------------
Each extracted comment is returned as a dictionary with the following keys:
    - type (str): One of 'class_decl', 'struct_decl', 'function_decl', etc.
    - name (str): Name of the declared symbol
    - location (str): Formatted file path and line number
    - comment (str): The raw documentation string
"""

import os
from typing import List, Dict, Any
from clang.cindex import Index, Cursor, CursorKind, Config


def format_location(loc, base_dir: str = "") -> str:
    """
    Format the file location into a relative or absolute string path.

    Args:
        loc: Clang source location object.
        base_dir (str): Project root path for relative formatting.

    Returns:
        str: Formatted path as 'relative_path:line' or 'filename:line'.
    """
    if loc.file:
        abs_path = str(loc.file)
        if base_dir:
            try:
                rel_path = os.path.relpath(abs_path, start=base_dir)
            except ValueError:
                rel_path = abs_path
        else:
            rel_path = os.path.basename(abs_path)
        return f"{rel_path}:{loc.line}"
    return "unknown"


def extract_comments_from_ast(
    cursor: Cursor, base_dir: str = ""
) -> List[Dict[str, Any]]:
    """
    Recursively walk the AST and extract inline comments associated with declarations.

    Args:
        cursor (Cursor): The Clang AST cursor from a parsed TranslationUnit.
        base_dir (str): Base directory for relative path formatting.

    Returns:
        List[Dict[str, Any]]: List of extracted documentation entries.
    """
    results = []

    def visit(node: Cursor):
        if (
            node.kind
            in (
                CursorKind.CLASS_DECL,
                CursorKind.STRUCT_DECL,
                CursorKind.CXX_METHOD,
                CursorKind.CONSTRUCTOR,
                CursorKind.FUNCTION_DECL,
            )
            and node.spelling
        ):

            comment = node.raw_comment
            if comment:
                results.append(
                    {
                        "type": node.kind.name.lower(),
                        "name": node.spelling,
                        "location": format_location(node.location, base_dir),
                        "comment": comment.strip(),
                    }
                )

        for child in node.get_children():
            visit(child)

    visit(cursor)
    return results


def extract_comments_from_files(
    filepaths: List[str], clang_args: List[str] = [], base_dir: str = ""
) -> List[Dict[str, Any]]:
    """
    Process multiple C++ files and extract inline documentation using Clang AST.

    Args:
        filepaths (List[str]): List of .cpp/.h/.hpp file paths to analyze.
        clang_args (List[str]): Optional Clang arguments (e.g., includes).
        base_dir (str): Optional root path for formatting relative file locations.

    Returns:
        List[Dict[str, Any]]: Aggregated list of documentation entries.
    """
    index = Index.create()
    all_entries = []

    for filepath in filepaths:
        try:
            tu = index.parse(filepath, args=clang_args)
            if tu:
                entries = extract_comments_from_ast(tu.cursor, base_dir)
                all_entries.extend(entries)
        except Exception as e:
            print(f"[WARN] Failed to parse {filepath}: {e}")

    return all_entries
