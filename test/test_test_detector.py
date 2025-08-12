"""
Unit tests for `inspect4cpp.analyzers.test_detector`.

These tests verify that the test file detection logic works correctly across
multiple well-known C/C++ testing frameworks and filters out false positives.

Coverage:
---------
1. **Framework detection accuracy**
   - Ensures each supported framework (GoogleTest, Catch2, Boost.Test, doctest,
     QtTest, CppUTest, Criterion, Unity) is correctly recognized and classified.
2. **False positive filtering**
   - Excludes files with misleading names (e.g., `dummy_test.cpp`, `main.cpp`)
     when no valid framework indicators are present.
3. **Directory keyword handling**
   - Ensures files in keyword-based folders (e.g., `specs/`) are ignored unless
     they contain a recognized framework.
4. **Summary integrity**
   - Confirms that `framework_summary` counts match the number of detected files
     for each framework.
5. **Detection evidence**
   - Asserts that framework classifications are supported by actual matching
     macros or include statements in the scanned files.

Test fixture layout:
--------------------
The `test_files/test_test_detector/` directory contains mock C++ files designed
to trigger or bypass the detection heuristics. Each file targets a specific
detection rule to ensure comprehensive coverage.
"""

import os
import pytest
from inspect4cpp.analyzers.test_detector import detect_tests_in_project

# Base directory containing the mock test C++ file structures
# This folder contains source files for various frameworks (GoogleTest, Catch2, etc.)
BASE_DIR = os.path.join(os.path.dirname(__file__), "test_files", "test_test_detector")


def get_test_files():
    """
    Helper function: 
    Runs the test detector on the BASE_DIR and returns the list of
    detected test file paths (relative to BASE_DIR).

    This allows us to reuse detection logic without repeating the 
    'detect_tests_in_project' call in multiple tests.
    """
    result = detect_tests_in_project(BASE_DIR)
    return result["test_files"]


@pytest.mark.parametrize(
    "filename, expected_framework",
    [
        ("test_math.cpp", "GoogleTest"),      # File using GoogleTest
        ("some_test.cpp", "Catch2"),          # File using Catch2
        ("boost_test.cpp", "Boost.Test"),     # File using Boost.Test
        ("doctest_test.cpp", "doctest"),      # File using doctest
        ("qt_test.cpp", "QtTest"),            # File using QtTest
        ("cpputest_test.cpp", "CppUTest"),    # File using CppUTest
        ("criterion_test.cpp", "Criterion"),  # File using Criterion
        ("unity_test.cpp", "Unity"),          # File using Unity
    ],
)
def test_each_framework_detected(filename, expected_framework):
    """
    Parameterized test:
    Verifies that each mock file representing a known framework is correctly
    detected by 'detect_tests_in_project' and classified under the expected framework.

    Steps:
    1. Run detection on BASE_DIR.
    2. Find the entry in 'files_detail' whose path ends with the given filename.
    3. Assert the file exists in detection results.
    4. Assert that its detected frameworks include the expected one.
    """
    result = detect_tests_in_project(BASE_DIR)
    files_detail = result["files_detail"]

    # Search for the file in detection results
    match = next((f for f in files_detail if f["path"].endswith(filename)), None)
    assert match is not None, f"{filename} should be detected"
    assert expected_framework in match["frameworks"], (
        f"{filename} should be classified as {expected_framework}"
    )


def test_ignore_false_positive_files():
    """
    Ensure that files that may look like tests by name but contain
    no known test framework indicators are excluded.

    In our fixtures:
    - dummy_test.cpp has "test" in the name but no includes/macros for frameworks.
    - main.cpp is just a main program entry point without test framework headers.

    Expectation:
    Neither file should appear in the detected test files list.
    """
    files = get_test_files()
    assert all("dummy_test.cpp" not in path for path in files)
    assert all("main.cpp" not in path for path in files)


def test_ignore_spec_file_without_framework():
    """
    Ensure that files in 'spec' or 'specs' folders are ignored if they do not
    actually include any recognized test framework.

    In our fixtures:
    - specs/math_spec.cpp contains no framework includes/macros.

    Expectation:
    This file should not appear in the detected test files list.
    """
    files = get_test_files()
    assert all("math_spec.cpp" not in path for path in files)


def test_framework_summary_counts_match_files():
    """
    Validate that the 'framework_summary' in the detection results
    matches the actual number of files detected for each framework.

    Steps:
    1. Run detection and get framework_summary (framework -> file count).
    2. For each framework, count how many file detail entries include it.
    3. Assert that the counts match exactly.
    """
    result = detect_tests_in_project(BASE_DIR)
    summary = result["framework_summary"]

    for fw, count in summary.items():
        # Find all files assigned to this framework
        detected_for_fw = [
            f for f in result["files_detail"] if fw in f["frameworks"]
        ]
        assert count == len(detected_for_fw), (
            f"Framework count mismatch for {fw}: "
            f"{count} != {len(detected_for_fw)}"
        )


def test_detected_macros_list_not_empty_for_frameworks():
    """
    Ensure that for every detected file belonging to a recognized framework
    (not 'Custom'), the 'macros' or 'includes' list is non-empty.

    Rationale:
    This guarantees that the framework classification was based on actual
    matching patterns (macros or includes) rather than accidental detection.
    """
    result = detect_tests_in_project(BASE_DIR)
    for detail in result["files_detail"]:
        # Only check real frameworks, skip 'Custom' classification
        if any(fw != "Custom" for fw in detail["frameworks"]):
            assert detail["macros"] or detail["includes"], (
                f"{detail['path']} should have macros or includes recorded"
            )
