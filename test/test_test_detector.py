import os
from inspect4cpp.analyzers.test_detector import detect_test_files

# Base directory containing mock test file structures
BASE_DIR = os.path.join(os.path.dirname(__file__), "test_files", "test_test_detector")

def test_detect_gtest_file():
    """
    Test detection of a GoogleTest-based file.

    Verifies that a file named 'test_math.cpp' which includes
    '#include <gtest/gtest.h>' is properly detected.
    """
    results = detect_test_files(BASE_DIR)
    assert any("test_math.cpp" in path for path in results)

def test_detect_catch2_file():
    """
    Test detection of a Catch2-based test file.

    Confirms that a file like 'some_test.cpp' with
    '#include "catch.hpp"' or 'catch2/catch.hpp' is detected.
    """
    results = detect_test_files(BASE_DIR)
    assert any("some_test.cpp" in path for path in results)

def test_ignore_non_test_named_spec_file():
    """
    Ensure files in suspicious directories like 'specs/' are ignored
    unless they include a known test framework.
    """
    results = detect_test_files(BASE_DIR)
    assert all("math_spec.cpp" not in path for path in results)

def test_ignore_main_file():
    """
    Ensure that files like 'main.cpp' are not classified as test files
    unless they include test framework headers.
    """
    results = detect_test_files(BASE_DIR)
    assert all("main.cpp" not in path for path in results)

def test_ignore_false_positive_by_name():
    """
    Ensure that files named like 'dummy_test.cpp' are excluded
    if they do not include a known test framework.
    """
    results = detect_test_files(BASE_DIR)
    assert all("dummy_test.cpp" not in path for path in results)
