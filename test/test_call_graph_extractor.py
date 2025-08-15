"""
test_call_graph_extractor.py

Unit tests for call_graph_extractor.py to ensure accurate caller-callee mapping
in various C++ scenarios:
- Simple call chains
- Multiple callers to a common function
- Class method invocations (including constructor calls)
- Recursive functions and unused declarations

This module uses ast_parser.parse_cpp_file to parse C++ source into a Clang AST,
and then extract_call_graph to analyze function call relationships.

Fixtures are located in test/test_files/test_call_graph_extractor.
"""

import os
import pytest
from inspect4cpp.analyzers.call_graph_extractor import extract_call_graph
from inspect4cpp.analyzers.ast_parser import parse_cpp_file

# Directory with C++ source fixtures for call graph testing
FIXTURE_DIR = os.path.join(
    os.path.dirname(__file__), "test_files", "test_call_graph_extractor"
)


@pytest.mark.parametrize(
    "filename,expected",
    [
        # Simple free function chain: main -> foo -> bar
        ("simple_calls.cpp", {"main": ["foo"], "foo": ["bar"], "bar": []}),
        # Two callers init and cleanup both call common()
        (
            "multiple_callers.cpp",
            {"main": ["a", "b"], "a": ["common"], "b": ["common"], "common": []},
        ),
        # Class methods including constructor and member invocation
        (
            "method_call.cpp",
            {
                "main": ["Worker::Worker", "Worker::execute"],
                "Worker::execute": ["Worker::setup"],
                "Worker::setup": [],
            },
        ),
        # Recursive function and an unused function
        (
            "recursive_and_unused.cpp",
            {"main": ["recurse"], "recurse": ["recurse"], "unused": []},
        ),
    ],
)
def test_extract_call_graph(filename, expected):
    """
    Verify that extract_call_graph produces the expected mapping for each fixture.

    The test:
      1. Parses the C++ source file to a TranslationUnit.
      2. Invokes call graph extraction on the AST cursor.
      3. Filters the result to only the expected keys and sorts each callee list.
      4. Asserts equality with the expected mapping.
    """
    # Parse the source file
    path = os.path.join(FIXTURE_DIR, filename)
    parsed = parse_cpp_file(path)
    assert parsed["success"], f"Failed to parse {filename}: {parsed['diagnostics']}"
    cursor = parsed["tu"].cursor

    # Extract the call graph
    call_graph = extract_call_graph(cursor)

    # Debug: print the full call graph
    for caller, callees in sorted(call_graph.items()):
        print(f"{caller} -> {callees}")

    # Filter and sort for comparison
    cleaned = {
        fn: sorted(callees) for fn, callees in call_graph.items() if fn in expected
    }

    assert (
        cleaned == expected
    ), f"Call graph mismatch for {filename}: got {cleaned}, expected {expected}"
