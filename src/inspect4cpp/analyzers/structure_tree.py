"""
structure_tree.py
=======================================================================

This module provides functionality to recursively build a JSON-like representation
of a project’s directory structure, specifically tailored for C/C++ codebases.

Key Features:
-------------
- Recursively scans a given root directory
- Filters files to include only source/header files (e.g., .cpp, .h, .hpp, .c, .cc)
- Optionally skips hidden files and folders
- Returns a nested dictionary structure suitable for visualisation or further processing

Function:
---------
- `build_directory_tree(path, ignore_hidden=True, allowed_exts=(...))`
    Builds a nested dictionary representing the folder hierarchy and relevant files.

Returns:
--------
A dictionary with structure:
{
    "name": "folder_name",
    "type": "directory",
    "children": [
        { "name": "file.cpp", "type": "file" },
        { "name": "subdir", "type": "directory", "children": [...] }
    ]
}
"""

import os

def build_directory_tree(path, ignore_hidden=True, allowed_exts=(".cpp", ".h", ".hpp", ".c", ".cc")):
    """
    Recursively build the directory tree rooted at `path`, filtering to show only C++ source files.

    Args:
        path (str): Root directory path
        ignore_hidden (bool): Whether to skip hidden files/folders (starting with .)
        allowed_exts (tuple): Allowed file extensions

    Returns:
        dict: Directory tree with nested files/folders
    """
    def is_valid(filename):
        return filename.endswith(allowed_exts) or os.path.isdir(os.path.join(path, filename))

    tree = {"name": os.path.basename(path), "type": "directory", "children": []}

    try:
        entries = sorted(os.listdir(path))
    except Exception as e:
        return {"name": os.path.basename(path), "error": str(e), "children": []}

    for entry in entries:
        if ignore_hidden and entry.startswith("."):
            continue

        full_path = os.path.join(path, entry)
        if os.path.isdir(full_path):
            subtree = build_directory_tree(full_path, ignore_hidden, allowed_exts)
            tree["children"].append(subtree)
        elif is_valid(entry):
            tree["children"].append({
                "name": entry,
                "type": "file"
            })

    return tree