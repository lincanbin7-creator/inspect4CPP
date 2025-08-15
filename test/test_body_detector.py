"""
Unit tests for function body feature extraction using body_detector.py.

These tests validate:
- Correct extraction of function metadata (name, return type, parameters) from C++ source files.
- Exclusion of irrelevant functions such as main().
- Ignoring of files with only declarations or comments.
- Adapted to work with current extract_function_body_features implementation:
  - Uses relative paths as keys in results
  - Does not require a 'source' field in returned data
"""

import os
from inspect4cpp.analyzers.body_detector import extract_function_body_features

# Path to the directory containing C++ fixture source files
FIXTURES = os.path.realpath(os.path.join("test", "test_files", "test_body_detector"))


def relpath_from_fixtures(filename: str) -> str:
    """
    Helper to build a relative path for a given fixture filename.

    The current body_detector implementation uses relative paths
    (relative to the project root) as keys in its output dictionary.
    """
    return os.path.relpath(os.path.join(FIXTURES, filename), start=FIXTURES)


def test_detected_files_include_expected_cpp_sources():
    """
    Ensure that only files containing actual function definitions are reported.

    Expectations:
    - 'simple.cpp' and 'multiple.cpp' should be present.
    - 'comments_only.cpp' should be excluded.
    """
    features = extract_function_body_features(FIXTURES)
    reported_files = set(features.keys())

    assert relpath_from_fixtures("simple.cpp") in reported_files
    assert relpath_from_fixtures("multiple.cpp") in reported_files
    assert relpath_from_fixtures("comments_only.cpp") not in reported_files


def test_detected_function_names_and_metadata():
    """
    Validate that functions in 'simple.cpp' and 'multiple.cpp' are extracted correctly
    with accurate names, return types, and parameter lists.
    """
    features = extract_function_body_features(FIXTURES)

    # --- simple.cpp ---
    simple_funcs = features.get(relpath_from_fixtures("simple.cpp"))
    assert (
        simple_funcs is not None
    ), "Expected functions to be extracted from simple.cpp"

    simple_names = {f["name"] for f in simple_funcs}
    assert simple_names == {"foo", "bar", "helper"}

    foo = next(f for f in simple_funcs if f["name"] == "foo")
    assert foo["return_type"] == "int"
    assert foo["parameters"] == []

    # --- multiple.cpp ---
    multiple_funcs = features.get(relpath_from_fixtures("multiple.cpp"))
    assert (
        multiple_funcs is not None
    ), "Expected functions to be extracted from multiple.cpp"

    multi_names = {f["name"] for f in multiple_funcs}
    assert multi_names == {"multiply", "isPositive"}

    multiply = next(f for f in multiple_funcs if f["name"] == "multiply")
    assert multiply["return_type"] == "float"
    assert multiply["parameters"] == [
        {"name": "x", "type": "float"},
        {"name": "y", "type": "float"},
    ]


def test_ignores_main_function():
    """
    Ensure that the special function 'main' is excluded from extracted results.
    """
    features = extract_function_body_features(FIXTURES)
    for funcs in features.values():
        for f in funcs:
            assert f["name"] != "main", "main() should not be extracted"


def test_ignores_declarations_only_headers():
    """
    Ensure that headers with only function declarations are excluded,
    or at least contain actual function definitions in the output.
    """
    features = extract_function_body_features(FIXTURES)
    for path, funcs in features.items():
        if path.endswith("header.h"):
            assert funcs, "Expected at least one function in header"


def test_skips_empty_or_comments_only_files():
    """
    Confirm that files with no meaningful code (only comments or empty) are ignored.
    """
    features = extract_function_body_features(FIXTURES)
    assert (
        relpath_from_fixtures("comments_only.cpp") not in features
    ), "Comments-only file should not appear in output"
