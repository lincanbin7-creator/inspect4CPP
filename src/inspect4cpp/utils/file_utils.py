"""
file_utils.py

Utilities for collecting C++ source files from directories and files.

This module provides high-level functions to:
- Recursively collect all C/C++ files in a directory
- Filter by common C/C++ extensions
- Use multi-threading for fast directory traversal
- Accept both file and directory inputs

Functions
---------
- collect_all_files: Gather all C/C++ source/header files with common extensions.
- collect_cpp_files: Collect C++ source files with support for single file input and parallel directory walking.
"""

import os
import concurrent.futures
from typing import List, Tuple


def collect_all_files(
    root_dir: str,
    extensions: Tuple[str, ...] = (".cpp", ".hpp", ".h", ".cxx", ".cc", ".c"),
) -> List[str]:
    """
    Recursively collect all C/C++ source and header files under the given root directory.

    Args:
        root_dir (str): Path to the root directory of the project.
        extensions (tuple): File extensions to include (default includes common C/C++ extensions).

    Returns:
        List[str]: A list of absolute file paths matching the given extensions.

    Raises:
        ValueError: If the directory does not exist or contains no matching files.
    """
    if not os.path.isdir(root_dir):
        raise ValueError(f"Directory not found: {root_dir}")

    collected_files = []

    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith(extensions):
                full_path = os.path.join(dirpath, filename)
                collected_files.append(os.path.abspath(full_path))

    if not collected_files:
        raise ValueError(f"No matching files found in: {root_dir}")

    return collected_files


def process_directory(
    root: str,
    dirs: List[str],
    files: List[str],
    extensions: List[str],
    cpp_files: List[str],
) -> None:
    """
    Processes a directory to find C++ source files and appends them to cpp_files.

    Args:
        root (str): The current directory path.
        dirs (list[str]): List of directories in the current directory.
        files (list[str]): List of file names in the current directory.
        extensions (list[str]): List of file extensions to match.
        cpp_files (list[str]): List to store the found C++ file paths.
    """
    for f in files:
        if any(f.endswith(ext) for ext in extensions):
            full_path = os.path.abspath(os.path.join(root, f))
            cpp_files.append(full_path)


def collect_cpp_files(
    path: str,
    recursive: bool = True,
    extensions: List[str] = None,
    max_workers: int = 4,
) -> List[str]:
    """
    Collects C++ source files from a given file or directory path.

    Args:
        path (str): A file or directory path to search.
        recursive (bool): If True, recursively walk subdirectories.
        extensions (list[str], optional): File extensions to match (default: common C++ extensions).
        max_workers (int, optional): Maximum number of workers for parallel processing.

    Returns:
        list[str]: A sorted list of C++ source file paths.

    Raises:
        ValueError: If path is invalid or no matching files are found.
    """
    extensions = extensions or [".cpp", ".cc", ".cxx", ".C"]
    cpp_files = []

    if os.path.isfile(path):
        if any(path.endswith(ext) for ext in extensions):
            return [os.path.abspath(path)]
        else:
            raise ValueError(
                f"File '{path}' does not match C++ extensions: {extensions}"
            )

    elif os.path.isdir(path):
        futures = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            for root, dirs, files in os.walk(path):
                dirs[:] = (
                    [d for d in dirs if not d.startswith(".")] if recursive else []
                )
                futures.append(
                    executor.submit(
                        process_directory, root, dirs, files, extensions, cpp_files
                    )
                )
            for future in concurrent.futures.as_completed(futures):
                future.result()

        if not cpp_files:
            raise ValueError(f"No C++ source files found in directory: {path}")

        return sorted(cpp_files)

    else:
        raise ValueError(f"Path does not exist or is not valid: {path}")
