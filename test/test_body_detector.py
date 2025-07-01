"""
Unit tests for function body feature extraction using body_detector.py.

These tests validate:
- Correct extraction of function metadata (name, return type, parameters, body) from C++ source files.
- Exclusion of irrelevant functions such as main().
- Ignoring of files with only declarations or comments.
"""

import os
from inspect4cpp.analyzers.body_detector import extract_function_body_features

# Path to fixture C++ files
FIXTURES = os.path.realpath(os.path.join("test", "test_files", "test_body_detector"))


def test_detected_files_include_expected_cpp_sources():
    """
    Ensure that only files containing actual function definitions are reported in the output.

    Expects:
    - simple.cpp and multiple.cpp to be included.
    - comments_only.cpp to be excluded.
    """
    features = extract_function_body_features(FIXTURES)
    reported_files = {os.path.basename(p) for p in features}

    assert "simple.cpp" in reported_files
    assert "multiple.cpp" in reported_files
    assert "comments_only.cpp" not in reported_files


def test_detected_function_names_and_sources():
    """
    Validate that functions in simple.cpp and multiple.cpp are extracted correctly
    with accurate names, return types, parameter lists, and source code snippets.
    """
    features = extract_function_body_features(FIXTURES)

    # Test simple.cpp
    simple_path = os.path.realpath(os.path.join(FIXTURES, "simple.cpp"))
    funcs = features.get(simple_path)
    assert funcs is not None, "Expected functions to be extracted from simple.cpp"

    simple_names = {f["name"] for f in funcs}
    assert simple_names == {"foo", "bar", "helper"}

    foo = next(f for f in funcs if f["name"] == "foo")
    assert foo["return_type"] == "int"
    assert foo["parameters"] == []
    assert "int foo()" in foo["source"]

    # Test multiple.cpp
    multiple_path = os.path.realpath(os.path.join(FIXTURES, "multiple.cpp"))
    funcs = features.get(multiple_path)
    assert funcs is not None, "Expected functions to be extracted from multiple.cpp"

    multi_names = {f["name"] for f in funcs}
    assert multi_names == {"multiply", "isPositive"}

    multiply = next(f for f in funcs if f["name"] == "multiply")
    assert multiply["return_type"] == "float"
    assert multiply["parameters"] == [
        {"name": "x", "type": "float"},
        {"name": "y", "type": "float"},
    ]
    assert "float multiply(float x, float y)" in multiply["source"]


def test_ignores_main_function():
    """
    Ensure that the special function main() is excluded from the extracted function list.
    """
    features = extract_function_body_features(FIXTURES)
    for funcs in features.values():
        for f in funcs:
            assert f["name"] != "main", "main() should not be extracted"


def test_ignores_declarations_only_headers():
    """
    If header.h is present, ensure it is only included in the output
    if it contains real function definitions (i.e., bodies with `{}`).

    This guards against mistakenly extracting declaration-only headers.
    """
    features = extract_function_body_features(FIXTURES)
    for path, funcs in features.items():
        if path.endswith("header.h"):
            assert any("{" in f["source"] for f in funcs), "Expected function definition in header"


def test_skips_empty_or_comments_only_files():
    """
    Confirm that files with no meaningful content (only comments or empty) are ignored.
    """
    features = extract_function_body_features(FIXTURES)
    comments_path = os.path.realpath(os.path.join(FIXTURES, "comments_only.cpp"))
    assert comments_path not in features, "Comments-only file should not appear in output"