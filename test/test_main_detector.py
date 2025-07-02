import os
import pytest
from clang.cindex import Index, TranslationUnit
from inspect4cpp.analyzers.main_detector import detect_main_functions

# Directory containing test C++ files for main function detection
TEST_DIR = os.path.join(os.path.dirname(__file__), "test_files", "test_main_detector")

def test_main_with_calls():
    """
    Test detection of a main() function that calls multiple other functions.

    Verifies:
    - 'init' and 'run' are correctly listed in `called_functions`
    - 'has_return' is True
    """
    result = detect_main_functions(TEST_DIR)
    file = os.path.join(TEST_DIR, "main_with_calls.cpp")
    assert file in result
    main_info = result[file][0]["feature"]
    assert set(main_info["called_functions"]) == {"init", "run"}
    assert main_info["has_return"] is True

def test_main_without_return():
    """
    Test detection of a main() function that has no return statement.

    Verifies:
    - Function 'greet' is listed in `called_functions`
    - 'has_return' is False
    """
    result = detect_main_functions(TEST_DIR)
    file = os.path.join(TEST_DIR, "main_without_return.cpp")
    assert file in result
    main_info = result[file][0]["feature"]
    assert "greet" in main_info["called_functions"]
    assert main_info["has_return"] is False

def test_main_using_variables():
    """
    Test detection of variable usage inside main(), especially `argc` and `argv`.

    Verifies:
    - `variables_used` contains both 'argc' and 'argv'
    - 'has_return' is True
    """
    result = detect_main_functions(TEST_DIR)
    file = os.path.join(TEST_DIR, "main_using_variables.cpp")
    assert file in result
    main_info = result[file][0]["feature"]
    assert "argc" in main_info["variables_used"]
    assert "argv" in main_info["variables_used"]
    assert main_info["has_return"] is True

def test_main_nested_calls():
    """
    Test detection of nested function calls inside main().

    Verifies:
    - Both 'setup' and 'run' appear in `called_functions` even if nested
    - 'has_return' is True
    """
    result = detect_main_functions(TEST_DIR)
    file = os.path.join(TEST_DIR, "main_nested_calls.cpp")
    assert file in result
    main_info = result[file][0]["feature"]
    assert all(fn in main_info["called_functions"] for fn in ("setup", "run"))
    assert main_info["has_return"] is True