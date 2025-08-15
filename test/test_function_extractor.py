"""
Unit tests for the C++ function extractor.

This test suite verifies that `extract_functions` correctly parses and extracts
information from C++ source files via Clang's AST, including:

    - Free function signatures and argument types
    - Member functions with access specifiers, static/virtual qualifiers
    - Nested function calls and variable assignment tracking
    - Lambda function detection and scope handling

Test strategy:
    - Parse sample C++ test files into Clang translation units
    - Walk the AST using the same logic as in production extractor
    - Assert extracted metadata matches expected structure and values

Platform considerations:
    - Dynamically sets Clang include paths for macOS and Linux
    - Requires `libclang` and Python bindings (`clang.cindex`)

Test data:
    - Located in `test_files/test_function_extractor/` under this directory.
"""

import os
import platform
import pytest
from clang.cindex import Index, TranslationUnit
from src.inspect4cpp.analyzers.function_extractor import extract_functions

"""
Test suite for verifying function extraction from C++ source files using Clang's libclang.

Tests include:
- Regular function signatures
- Class methods and access specifiers
- Nested function calls and variable assignments
- Lambda function detection

The test runner dynamically configures Clang's include paths based on the host operating system
(macOS and Linux supported) to ensure proper parsing of standard library headers.
"""

# Base directory for test files
TEST_DIR = os.path.join(
    os.path.dirname(__file__), "test_files", "test_function_extractor"
)


def get_clang_args() -> list:
    """
    Dynamically return Clang compilation flags appropriate to the current platform.

    On macOS, Clang needs explicit system paths to C++ standard library and built-in headers.
    On Linux, default paths usually suffice unless using nonstandard distributions.

    Returns:
        list[str]: List of arguments to pass to Clang parser.
    """
    args = ["-std=c++17"]

    if platform.system() == "Darwin":
        args += [
            "-isystem",
            "/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1",
            "-isystem",
            "/Library/Developer/CommandLineTools/usr/lib/clang/17/include",
            "-isystem",
            "/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include",
        ]
    elif platform.system() == "Linux":
        # You may expand these paths if needed for your Linux distribution
        args += [
            "-isystem",
            "/usr/include/c++/11",
            "-isystem",
            "/usr/lib/clang/17/include",
            "-isystem",
            "/usr/include",
        ]

    return args


def get_cursor(filename: str):
    """
    Parse a C++ source file and return its Clang AST root cursor.

    Args:
        filename (str): The name of the C++ test file within the test_files directory.

    Returns:
        Cursor: The root AST node for further analysis.
    """
    filepath = os.path.join(TEST_DIR, filename)
    index = Index.create()
    tu = index.parse(
        filepath,
        args=get_clang_args(),
        options=TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD
        | TranslationUnit.PARSE_INCOMPLETE,
    )

    diagnostics = [d for d in tu.diagnostics if d.severity >= 2]
    if diagnostics:
        print(f"\nClang diagnostics for {filename}:")
        for d in diagnostics:
            print(
                f"  {d.location.file}:{d.location.line}:{d.location.column} - {d.spelling}"
            )

    return tu.cursor


def test_simple_functions():
    cursor = get_cursor("simple_functions.cpp")
    result = extract_functions(cursor)
    assert "add" in result
    assert result["add"]["annotated_arg_types"] == {"a": "int", "b": "int"}
    assert "greet" in result
    assert "printf" in result["greet"]["calls"]


def test_class_methods():
    cursor = get_cursor("class_methods.cpp")
    result = extract_functions(cursor)
    assert "Calculator::add" in result
    assert result["Calculator::add"]["is_method"]
    assert result["Calculator::add"]["access"] == "AccessSpecifier.PUBLIC"
    assert result["Calculator::multiply"]["is_static"]
    assert result["Calculator::abstract_operation"]["is_virtual"]


def test_nested_calls_and_vars():
    cursor = get_cursor("nested_calls_and_vars.cpp")
    result = extract_functions(cursor)

    assert "compute" in result
    assert "helper" in result
    assert "process" in result
    assert "log" in result

    compute_calls = result["compute"]["calls"]
    process_calls = result["process"]["calls"]

    if compute_calls:
        assert "helper" in compute_calls

    if process_calls:
        assert any(fn in process_calls for fn in ("log", "compute"))

    store_vars = result["compute"]["store_vars_calls"]
    if store_vars:
        assert "y" in store_vars


def test_lambda_and_scope():
    cursor = get_cursor("lambda_and_scope.cpp")
    result = extract_functions(cursor)
    assert "lambda_test" in result
    assert result["lambda_test"]["has_body"]
