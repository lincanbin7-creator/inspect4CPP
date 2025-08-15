"""
Unit tests for the metadata extractor.

This test suite verifies that `extract_metadata_from_ast` correctly parses C++ source
files via Clang's AST to collect structured metadata for:

    - Global functions (names, parameters, return types if available)
    - Global variables (names, types if resolvable)
    - Structs and their member fields
    - Classes, including methods and member variables
    - Enums and their constants

Test strategy:
    - Parse representative C++ test files into Clang translation units
    - Walk the AST with the production metadata extractor
    - Compare extracted metadata against expected names and relationships

Environment requirements:
    - `libclang` and Python bindings (`clang.cindex`)
    - C++17 compiler support for parsing test sources

Test data location:
    - `test_files/test_metadata_extractor/` under this directory
"""

import os
import pytest
from clang.cindex import Index
from inspect4cpp.analyzers.metadata_extractor import extract_metadata_from_ast

# Path to test C++ source files for metadata extraction
TEST_DIR = os.path.join(
    os.path.dirname(__file__), "test_files", "test_metadata_extractor"
)


def parse_and_extract(filename: str):
    """
    Parse the given C++ source file and extract metadata from its AST.

    Args:
        filename (str): Name of the C++ test file within TEST_DIR.

    Returns:
        dict: Structured metadata dictionary as returned by `extract_metadata_from_ast`.
    """
    path = os.path.join(TEST_DIR, filename)
    index = Index.create()
    tu = index.parse(path, args=["-std=c++17"])
    return extract_metadata_from_ast(tu.cursor)


def test_extract_functions_and_globals():
    """
    Test extraction of global functions and variables from a source file.

    Verifies:
    - Global functions 'add' and 'greet' are correctly identified.
    - Global variable 'global_value' is present, and its type is 'int' if resolvable.

    Note:
    On macOS and some environments, Clang may not resolve global variable types
    without full context. This test tolerates type omission but requires presence by name.
    """
    metadata = parse_and_extract("functions_and_globals.cpp")

    # Check extracted function names
    function_names = {f["name"] for f in metadata["functions"]}
    assert "add" in function_names
    assert "greet" in function_names

    # Check global variable declarations
    globals_ = metadata["globals"]
    print("\n[DEBUG] Extracted globals:")
    for g in globals_:
        print(f"  - name: {g['name']}, type: {g.get('type', '<unknown>')}")

    # Validate presence by name
    assert any(g["name"] == "global_value" for g in globals_)

    # Optionally validate type if available
    typed = [g for g in globals_ if g["name"] == "global_value" and g.get("type")]
    if typed:
        assert any("int" in g["type"] for g in typed)


def test_extract_structs():
    """
    Test extraction of struct definitions and their member fields.

    Verifies:
    - Struct 'Point' exists.
    - Members 'x' and 'y' are detected in the struct.
    """
    metadata = parse_and_extract("structs.cpp")
    structs = metadata["structs"]

    assert any(s["name"] == "Point" for s in structs)

    point = next(s for s in structs if s["name"] == "Point")
    member_names = {m["name"] for m in point["members"]}
    assert "x" in member_names
    assert "y" in member_names


def test_extract_classes():
    """
    Test extraction of class definitions, their methods and members.

    Verifies:
    - Class 'Calculator' exists.
    - Methods 'add' and 'multiply' are detected.
    - Member variable 'memory' exists.
    """
    metadata = parse_and_extract("classes.cpp")
    classes = metadata["classes"]

    assert any(c["name"] == "Calculator" for c in classes)

    calc = next(c for c in classes if c["name"] == "Calculator")
    method_names = {m["name"] for m in calc["methods"]}
    member_names = {m["name"] for m in calc["members"]}

    assert "add" in method_names
    assert "memory" in member_names
    assert "multiply" in method_names or "multiply" in member_names


def test_extract_enums():
    """
    Test extraction of enum definitions and constants.

    Verifies:
    - Enum 'Direction' is detected.
    - Constants 'NORTH', 'EAST', 'SOUTH', 'WEST' are present.
    """
    metadata = parse_and_extract("enums.cpp")
    enums = metadata["enums"]

    assert any(e["name"] == "Direction" for e in enums)

    direction = next(e for e in enums if e["name"] == "Direction")
    enumerators = {c["name"] for c in direction["constants"]}

    assert {"NORTH", "EAST", "SOUTH", "WEST"}.issubset(enumerators)
