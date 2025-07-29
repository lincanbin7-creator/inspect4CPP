"""
ast_parser.py
====================================================================

This module provides functionality for dynamically locating and configuring
libclang, parsing C/C++ source files, printing abstract syntax trees (AST),
and extracting source code segments corresponding to AST nodes. It is intended
for use in static analysis tools, development environments, and code auditing systems.

Key Features
------------
1. **libclang Resolution**
   - Checks the `LIBCLANG_PATH` environment variable.
   - Falls back to platform-specific heuristics and system discovery tools such as
     `pkg-config` or `ctypes.util.find_library`.

2. **Source File Parsing**
   - `parse_cpp_file`: Parses individual C++ files, reporting diagnostics and optionally
     displaying AST structure.
   - `parse_multiple_cpp_files`: Iteratively parses multiple files and summarises results.

3. **AST Traversal and Inspection**
   - `print_ast`: Recursively traverses and prints the AST. Supports filtering by node kind
     and limiting traversal depth.

4. **Source Code Extraction**
   - `get_source_segment`: Extracts the exact source code spanned by a given Clang AST node,
     with optional file content caching for efficiency.

Environment Variables
---------------------
- `LIBCLANG_PATH`: May be set to the absolute path of the `libclang` shared library
  (e.g. `.so`, `.dylib`, or `.dll`) to override automatic detection.

Dependencies
------------
- Python 3.8 or higher
- `clang` Python bindings (provided via LLVM)
- Standard libraries: `os`, `platform`, `ctypes`, `subprocess`, `logging`, etc.

Platform Support
----------------
- macOS (e.g., `/opt/homebrew/opt/llvm/lib/libclang.dylib`)
- Linux (e.g., `/usr/lib/llvm-14/lib/libclang.so`)
- Windows (e.g., `C:/Program Files/LLVM/bin/libclang.dll`)

Logging
-------
The module uses the standard `logging` module (default level: INFO) to report
status messages, errors, and parsing diagnostics. All errors are logged with
contextual information to aid debugging and traceability.
"""

import os
import platform
import clang.cindex
from clang.cindex import Config
import ctypes.util
import time
import concurrent.futures
import logging
import subprocess

# Setup logging - configure logging once at the top level
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def get_libclang_path():
    """
    Returns the path to the libclang shared library.

    This function first checks the 'LIBCLANG_PATH' environment variable. If it is set and the path exists,
    it returns that path. Otherwise, it falls back to guessing common installation paths based on the OS.

    Returns:
        str: Path to the libclang shared library.

    Raises:
        RuntimeError: If no valid path can be found.
    """
    # Check environment variable for LIBCLANG_PATH
    env_path = os.getenv("LIBCLANG_PATH")
    if env_path:
        if os.path.exists(env_path) and os.path.isfile(env_path):
            logger.info(f"Using libclang from environment: {env_path}")
            return env_path
        else:
            logger.warning(
                f"LIBCLANG_PATH is set but path does not exist or is not a file: {env_path}"
            )

    # Fallback to automatic detection
    return guess_libclang_path()


def guess_libclang_path():
    """
    Attempts to locate the libclang shared library by checking common installation paths
    based on the current operating system.

    Returns:
        str: Path to the libclang shared library if found.

    Raises:
        RuntimeError: If no valid path is found.
    """
    # Try using system-provided lookup (with pkg-config or llvm-config if available)
    try:
        # Use pkg-config if available
        libname = (
            subprocess.check_output(["pkg-config", "--libs", "clang"]).decode().strip()
        )
        if libname and os.path.exists(libname):
            logger.info(f"Found libclang via pkg-config: {libname}")
            return libname
    except subprocess.CalledProcessError:
        pass  # If pkg-config fails, fall back to find_library

    # If pkg-config is not available, fallback to find_library
    libname = ctypes.util.find_library("clang")
    if libname and os.path.exists(libname):
        logger.info(f"Found libclang via system lookup: {libname}")
        return libname

    # Guess based on the OS
    system = platform.system()
    common_paths = []

    if system == "Darwin":  # macOS
        common_paths = [
            "/opt/homebrew/opt/llvm/lib/libclang.dylib",
            "/usr/local/opt/llvm/lib/libclang.dylib",
        ]
    elif system == "Linux":
        common_paths = [
            "/usr/lib/llvm-14/lib/libclang.so",
            "/usr/lib/llvm-15/lib/libclang.so",
            "/usr/lib/llvm-16/lib/libclang.so",
            "/usr/lib/x86_64-linux-gnu/libclang-14.so.1",
        ]
    elif system == "Windows":
        common_paths = [
            "C:/Program Files/LLVM/bin/libclang.dll",
            "C:/LLVM/bin/libclang.dll",
        ]
    else:
        raise RuntimeError(f"Unsupported operating system: {system}")

    for path in common_paths:
        if os.path.exists(path):
            logger.info(f"Found libclang at: {path}")
            return path

    # If no valid path is found, raise an error
    raise RuntimeError(
        f"libclang not found. Please install LLVM or set the LIBCLANG_PATH environment variable. "
        f"System: {system}, Architecture: {platform.machine()}"
    )


# Main part to get libclang path and set it in Clang config
try:
    # Get libclang path
    libclang_path = get_libclang_path()

    # Set libclang path in Clang config
    Config.set_library_file(libclang_path)
    logger.info(f"Successfully set libclang path: {libclang_path}")

except RuntimeError as e:
    # If libclang path is not found, log the error and exit gracefully
    logger.error(f"Error finding libclang path: {e}")
    # Optionally, raise the exception again or handle further
    raise


def parse_cpp_file(
    filepath,
    clang_args=None,
    check_only=False,
    verbose=False,
    show_ast=False,
    output=None,
):
    """
    Parses a C++ source file and optionally returns the AST and diagnostics.

    Args:
        filepath (str): Path to the C++ file to be parsed.
        clang_args (list[str], optional): Clang compilation flags (e.g., ['-std=c++17']).
        check_only (bool): If True, only checks if parsing succeeds.
        verbose (bool): If True, prints diagnostics to console.
        show_ast (bool): If True, prints AST structure to the output file.
        output (file-like, optional): A writable file object to redirect output.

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
    clang_args = clang_args or ["-std=c++17"]

    try:
        tu = index.parse(filepath, args=clang_args)
    except clang.cindex.TranslationUnitLoadError as e:
        logger.error(f"Error parsing {filepath}: {str(e)}")
        return {
            "success": False,
            "tu": None,
            "diagnostics": [str(e)],
            "filepath": filepath,
        }
    except Exception as e:
        logger.error(f"Unexpected error while parsing {filepath}: {str(e)}")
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
    filepaths,
    clang_args=None,
    check_only=False,
    verbose=False,
    show_ast=False,
    output=None,
):
    """
    Parses multiple C++ source files and returns a dictionary of their results.

    Args:
        filepaths (list[str]): C++ source files to parse.
        clang_args (list[str], optional): Compilation flags.
        check_only (bool): Skip output and diagnostics.
        verbose (bool): Print diagnostics.
        show_ast (bool): Print ASTs.
        output (file-like, optional): Output stream for messages.

    Returns:
        dict[str, dict]: Filepath mapped to individual parse results.
    """
    results = {}
    total_files = len(filepaths)
    start_time = time.time()

    for idx, path in enumerate(filepaths, start=1):
        print(f"\n[{idx}/{total_files}] Parsing {path}")
        if output:
            output.write(f"[{idx}/{total_files}] Parsing {path}\n")

        try:
            result = parse_cpp_file(
                filepath=path,
                clang_args=clang_args,
                check_only=check_only,
                verbose=verbose,
                show_ast=show_ast,
                output=output,
            )
        except Exception as e:
            logger.error(f"Error parsing file {path}: {str(e)}")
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


def print_ast(cursor, indent=0, max_depth=None, filter_kinds=None, output=None):
    """
    Recursively traverses and prints the AST (Abstract Syntax Tree) starting from the given Clang cursor.

    Args:
        cursor (clang.cindex.Cursor): The root AST node to traverse.
        indent (int): Indentation level (used for nested display).
        max_depth (int, optional): Maximum recursive depth to print. If None, no limit is enforced.
        filter_kinds (set[CursorKind], optional): If provided, only nodes matching these kinds are printed.
                                                  All nodes are still traversed to reach matching children.
        output (file-like, optional): If provided, output will be written here instead of stdout.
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


def get_source_segment(node, file_cache=None):
    """
    Extract the source code snippet corresponding to a Clang AST node.

    This function retrieves the exact portion of source code that the given
    clang.cindex.Cursor node spans, using the file location and line/column
    extents. It handles file caching for efficiency and performs defensive
    checks to avoid errors with invalid inputs.

    Args:
        node (clang.cindex.Cursor): The AST node whose source code is to be extracted.
        file_cache (dict, optional): A cache to store lines of each source file
            to avoid repeatedly opening and reading the same file.

    Returns:
        str: The extracted source code snippet as a string. Returns an empty string
        if extraction fails or if the node is not a valid Cursor.
    """
    # Defensive check: node must have 'extent' (e.g., must be a Cursor)
    if not hasattr(node, "extent"):
        logger.error(f"get_source_segment() expects a Cursor, got: {type(node)}")
        return ""

    try:
        extent = node.extent
        start = extent.start
        end = extent.end

        # Ensure the start and end positions are from the same file
        if not (start.file and end.file and start.file.name == end.file.name):
            return ""

        file_path = start.file.name

        # Initialize cache if not provided
        if file_cache is None:
            file_cache = {}

        # Load file content and cache it if not already cached
        if file_path not in file_cache:
            with open(file_path, "r", encoding="utf-8") as f:
                file_cache[file_path] = f.readlines()

        lines = file_cache[file_path]

        # Extract lines spanning from start to end
        snippet_lines = lines[start.line - 1 : end.line]

        # Trim the first and last lines according to column bounds
        snippet_lines[0] = snippet_lines[0][start.column - 1 :]  # Trim start line
        snippet_lines[-1] = snippet_lines[-1][: end.column - 1]  # Trim end line

        # Return the combined trimmed lines
        return "".join(snippet_lines).strip()

    except Exception as e:
        # Log and fail gracefully
        logger.error(f"Error extracting source segment: {e}")
        return ""


def extract_ast_json(cursor, max_depth=None, filter_kinds=None, depth=0):
    """
    Recursively extract AST nodes from a Clang cursor into a JSON-serializable structure.

    Args:
        cursor: The current Clang AST cursor.
        max_depth: Maximum traversal depth.
        filter_kinds: Set of CursorKind to include; if None, include all.
        depth: Current traversal depth (used internally for recursion).

    Returns:
        dict or None: JSON-serializable AST node or None if filtered out.
    """
    if max_depth is not None and depth > max_depth:
        return None
    if filter_kinds and cursor.kind not in filter_kinds:
        return None

    node = {
        "kind": str(cursor.kind).split(".")[-1],
        "spelling": cursor.spelling,
        "location": {
            "file": str(cursor.location.file) if cursor.location.file else None,
            "line": cursor.location.line,
            "column": cursor.location.column,
        },
        "children": [],
    }

    for child in cursor.get_children():
        child_node = extract_ast_json(child, max_depth, filter_kinds, depth + 1)
        if child_node:
            node["children"].append(child_node)

    return node
