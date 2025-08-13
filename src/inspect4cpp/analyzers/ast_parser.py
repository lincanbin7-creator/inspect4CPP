"""
ast_parser.py
====================================================================
C++ AST utilities powered by libclang (auto-initialized).

Overview
--------
This module provides:
  1) C++ source parsing via libclang
  2) Recursive AST printing with optional filtering
  3) Source snippet extraction for AST nodes
  4) Batch parsing helpers and compact AST summaries

Key design change
-----------------
*libclang discovery/initialization is no longer handled here.*
Instead, it is delegated to `libclang_auto` which is imported at the top for
its side-effect (auto-initialization). This removes the need for users to set
`LIBCLANG_PATH` manually and makes the module portable across HPC clusters,
virtualenvs (pip `libclang`), system LLVM installs, and conda environments.

Usage
-----
Importing this module automatically ensures `clang.cindex` is bound to a
working libclang shared library:

    from inspect4cpp.analyzers.ast_parser import parse_cpp_file, print_ast

If you prefer manual control of initialization, modify `libclang_auto.py` to
disable its auto-run block and call `initialize_libclang()` early in your app.

Environment variables (optional)
--------------------------------
- LIBCLANG_PATH: May point to the libclang *file* or the *directory* containing it.
                 Normally you do not need to set this; `libclang_auto` resolves it.

Dependencies
------------
- Python 3.8+
- libclang (from pip wheel `libclang` or a system/conda LLVM install)
- clang Python bindings (provided with LLVM / clang.cindex)

Logging
-------
This module uses the standard `logging` package (default level: INFO). Adjust
from your application as needed.

"""

from __future__ import annotations

import logging
import os
import time
from typing import Iterable, Optional, Set

# -----------------------------------------------------------------------------
# Ensure libclang is located and initialized BEFORE importing clang.cindex.
# This import performs the initialization as a side-effect.
# -----------------------------------------------------------------------------
from . import libclang_auto  # noqa: F401  # side-effect: initializes libclang

import clang.cindex  # after libclang is initialized

# Configure logging once at module import (application can override later)
logger = logging.getLogger(__name__)
if not logging.getLogger().handlers:
    logging.basicConfig(level=logging.INFO)


def parse_cpp_file(
    filepath: str,
    clang_args: Optional[Iterable[str]] = None,
    check_only: bool = False,
    verbose: bool = False,
    show_ast: bool = False,
    output=None,
):
    """
    Parse a single C/C++ source file using libclang.

    Args:
        filepath: Path to the C/C++ file.
        clang_args: Iterable of extra clang flags (e.g., ['-std=c++17']).
        check_only: If True, only indicates success/failure (still returns diagnostics).
        verbose: If True, prints diagnostics to stdout and/or `output`.
        show_ast: If True, prints the AST to stdout and/or `output`.
        output: Optional writable stream to mirror printed output.

    Returns:
        dict: {
            "success": bool,
            "tu": clang.cindex.TranslationUnit | None,
            "diagnostics": list[str],
            "filepath": str
        }
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    if not os.path.isfile(filepath):
        raise ValueError(f"The path {filepath} is not a valid file.")

    index = clang.cindex.Index.create()
    args = list(clang_args) if clang_args is not None else ["-std=c++17"]

    try:
        tu = index.parse(filepath, args=args)
    except clang.cindex.TranslationUnitLoadError as e:
        logger.error(f"Error parsing {filepath}: {e}")
        return {
            "success": False,
            "tu": None,
            "diagnostics": [str(e)],
            "filepath": filepath,
        }
    except Exception as e:
        logger.error(f"Unexpected error while parsing {filepath}: {e}")
        return {
            "success": False,
            "tu": None,
            "diagnostics": [f"Unexpected error: {e}"],
            "filepath": filepath,
        }

    diagnostics = [str(d) for d in tu.diagnostics if d.severity >= 1]

    if verbose and diagnostics:
        diag_header = f"[Diagnostics] {filepath}:"
        print(diag_header)
        if output:
            output.write(diag_header + "\n")
        for d in diagnostics:
            line = " - " + str(d)
            print(line)
            if output:
                output.write(line + "\n")

    if show_ast:
        ast_header = f"[AST] {filepath}:"
        print(ast_header)
        if output:
            output.write(ast_header + "\n")
        print_ast(tu.cursor, output=output)

    return {
        "success": len(diagnostics) == 0,
        "tu": tu,
        "diagnostics": diagnostics,
        "filepath": filepath,
    }


def parse_multiple_cpp_files(
    filepaths: Iterable[str],
    clang_args: Optional[Iterable[str]] = None,
    check_only: bool = False,
    verbose: bool = False,
    show_ast: bool = False,
    output=None,
):
    """
    Parse multiple C/C++ files and return a mapping of results.

    Args:
        filepaths: Iterable of source file paths.
        clang_args: Extra clang flags.
        check_only: Skip AST printing; still returns diagnostics.
        verbose: Print diagnostics if present.
        show_ast: Print ASTs after parsing each file.
        output: Optional writable stream for mirrored output.

    Returns:
        dict[str, dict]: { filepath -> parse result dict }
    """
    results = {}
    fp_list = list(filepaths)
    total_files = len(fp_list)
    start_time = time.time()

    for idx, path in enumerate(fp_list, start=1):
        msg = f"[{idx}/{total_files}] Parsing {path}"
        print("\n" + msg)
        if output:
            output.write(msg + "\n")

        try:
            result = parse_cpp_file(
                filepath=path,
                clang_args=clang_args,
                check_only=check_only,
                verbose=verbose,
                show_ast=show_ast,
                output=output,
            )
        except Exception as e:  # defensive: keep batch parsing running
            logger.error(f"Error parsing file {path}: {e}")
            result = {
                "success": False,
                "tu": None,
                "diagnostics": [f"Exception: {type(e).__name__}: {e}"],
                "filepath": path,
            }

        results[path] = result

    duration = round(time.time() - start_time, 2)
    summary = (
        f"\n=== Summary ===\n"
        f"Total files: {total_files}\n"
        f"Elapsed time: {duration} seconds"
    )
    print(summary)
    if output:
        output.write(summary + "\n")

    return results


def print_ast(
    cursor: clang.cindex.Cursor,
    indent: int = 0,
    max_depth: Optional[int] = None,
    filter_kinds: Optional[Set[clang.cindex.CursorKind]] = None,
    output=None,
):
    """
    Recursively print the AST starting at `cursor`.

    Args:
        cursor: Root cursor to traverse.
        indent: Current indentation level (used internally).
        max_depth: If provided, stop traversal deeper than this depth.
        filter_kinds: If provided, print only nodes matching these kinds.
                      (Traversal still visits all nodes to reach children.)
        output: Optional writable stream to mirror the output.

    Notes:
        - Depth limit applies to printing and traversal beyond that depth.
        - Location (filename:line) is printed when available.
    """
    if max_depth is not None and indent > max_depth:
        return

    should_print = not filter_kinds or cursor.kind in filter_kinds

    if should_print:
        location = cursor.location
        if location.file:
            filename = os.path.basename(str(location.file))
            loc_str = f" [{filename}:{location.line}]"
        else:
            loc_str = ""

        node_str = f"[{cursor.kind.name}] {cursor.spelling or '<anonymous>'}{loc_str}"
        line = "  " * indent + node_str
        if output:
            output.write(line + "\n")
        else:
            print(line)

    for child in cursor.get_children():
        print_ast(
            child,
            indent + 1,
            max_depth=max_depth,
            filter_kinds=filter_kinds,
            output=output,
        )


def get_source_segment(
    node: clang.cindex.Cursor, file_cache: Optional[dict] = None
) -> str:
    """
    Extract the exact source code segment spanned by `node`.

    Args:
        node: A libclang Cursor with a valid `extent`.
        file_cache: Optional {file_path: list[str]} cache to avoid repeated I/O.

    Returns:
        The trimmed source snippet as a string, or "" on failure.
    """
    if not hasattr(node, "extent"):
        logger.error(f"get_source_segment() expects a Cursor, got: {type(node)}")
        return ""

    try:
        extent = node.extent
        start = extent.start
        end = extent.end

        # Ensure both endpoints are within the same file
        if not (start.file and end.file and start.file.name == end.file.name):
            return ""

        file_path = start.file.name

        # Initialize cache if not provided
        if file_cache is None:
            file_cache = {}

        # Load file content (cached)
        if file_path not in file_cache:
            with open(file_path, "r", encoding="utf-8") as f:
                file_cache[file_path] = f.readlines()

        lines = file_cache[file_path]

        # Extract lines spanning from start to end
        snippet_lines = lines[start.line - 1 : end.line]

        # Trim first/last line by column bounds
        snippet_lines[0] = snippet_lines[0][start.column - 1 :]
        snippet_lines[-1] = snippet_lines[-1][: end.column - 1]

        return "".join(snippet_lines).strip()

    except Exception as e:
        logger.error(f"Error extracting source segment: {e}")
        return ""


def extract_ast_summary(
    cursor: clang.cindex.Cursor,
    kinds: Optional[Set[clang.cindex.CursorKind]] = None,
    max_depth: Optional[int] = None,
):
    """
    Build a compact, recursive AST summary starting at `cursor`.

    Rules:
      - Always include the root node (depth == 0).
      - Apply the `kinds` filter to children only.
      - Limit recursion by `max_depth` if provided.

    Returns:
        dict | None: Nested structure with keys:
            {
              "kind": str,
              "spelling": str | None,
              "line": int,
              "column": int,
              "children": [ ... ]
            }
        Returns None if the entire subtree is excluded by filters/depth.
    """

    def recurse(node: clang.cindex.Cursor, depth: int = 0):
        if max_depth is not None and depth > max_depth:
            return None

        include_node = (depth == 0) or (kinds is None or node.kind in kinds)
        if not include_node:
            return None

        result = {
            "kind": str(node.kind).split(".")[-1],
            "spelling": node.spelling,
            "line": node.location.line,
            "column": node.location.column,
            "children": [],
        }

        for child in node.get_children():
            child_data = recurse(child, depth + 1)
            if child_data:
                result["children"].append(child_data)

        return result

    return recurse(cursor)
