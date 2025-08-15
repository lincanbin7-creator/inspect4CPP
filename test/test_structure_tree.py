"""
Unit tests for the structure tree generator.

This test suite verifies that `build_directory_tree` correctly scans a project
directory and produces a structured representation of its contents while applying
filtering rules.

Test coverage includes:
    - Correct naming and typing of the root directory node
    - Inclusion of valid C++ source/header files (.cpp, .cc, .h, .hpp)
    - Exclusion of files with unsupported extensions (e.g., .txt, .py)
    - Ignoring hidden files and directories by default
    - Recursively including subdirectories and their valid files

Test strategy:
    - Use a fixture directory with a mix of allowed and disallowed files
    - Assert presence or absence of specific files/folders according to the rules
    - Validate correct nesting of subdirectories in the tree

Test data location:
    - `test_files/test_structure_tree/` under this directory
"""

import os
import pytest
from inspect4cpp.analyzers.structure_tree import build_directory_tree

# Define the test directory for structure_tree tests
TEST_DIR = os.path.join(os.path.dirname(__file__), "test_files", "test_structure_tree")


def test_basic_tree_structure():
    """
    Test the basic construction of a directory tree.

    Ensures:
    - Top-level directory is correctly named and typed
    - C++ source files are included (.cpp, .h)
    - Non-C++ files (e.g., .txt) are excluded by default
    - Hidden files (e.g., .hidden_file) are ignored
    - Subdirectories are detected and included
    """
    tree = build_directory_tree(TEST_DIR)

    assert tree["name"] == "test_structure_tree"
    assert tree["type"] == "directory"

    top_level_names = sorted(child["name"] for child in tree["children"])

    assert "main.cpp" in top_level_names
    assert "util.h" in top_level_names
    assert "readme.txt" not in top_level_names  # filtered by extension
    assert ".hidden_file" not in top_level_names  # hidden file ignored
    assert "subdir" in top_level_names


def test_subdirectory_inclusion():
    """
    Test that subdirectories are correctly parsed and their valid C++ files included.

    Ensures:
    - subdir appears as a directory node
    - Only files with allowed extensions appear within
    - Non-C++ files in subdirectories are excluded
    """
    tree = build_directory_tree(TEST_DIR)

    subdir_node = next(child for child in tree["children"] if child["name"] == "subdir")
    assert subdir_node["type"] == "directory"

    subdir_files = sorted(c["name"] for c in subdir_node["children"])
    assert "module.cc" in subdir_files
    assert "helper.hpp" in subdir_files
    assert "script.py" not in subdir_files  # filtered by extension


def test_ignore_hidden_folder():
    """
    Test that hidden folders are ignored when ignore_hidden=True (default).

    Ensures:
    - Directories beginning with '.' are not included in the result
    - Their contents are not traversed
    """
    tree = build_directory_tree(TEST_DIR)

    top_level_names = [child["name"] for child in tree["children"]]
    assert ".hidden_dir" not in top_level_names
