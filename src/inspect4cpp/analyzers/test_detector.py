import os
import re
from typing import List
from inspect4cpp.utils.file_utils import collect_all_files

# Regex patterns to identify test files by name or directory
_TEST_DIR_PATTERN = re.compile(r".*[/\\](?:tests?|spec)[/\\].*", re.IGNORECASE)
_TEST_FILENAME_PATTERNS = [
    re.compile(r".*/test_.*\.(?:c|cc|cpp|cxx)$", re.IGNORECASE),
    re.compile(r".*/.*_test\.(?:c|cc|cpp|cxx)$", re.IGNORECASE),
    re.compile(r".*/.*Test.*\.(?:c|cc|cpp|cxx)$", re.IGNORECASE),
]

# Content patterns to confirm a test file by included test frameworks
_CONTENT_PATTERNS = [
    re.compile(r'#include\s*<gtest/gtest\.h>'),
    re.compile(r'#include\s*"catch2?/catch\.hpp"'),
    re.compile(r'#include\s*<boost/test/unit_test\.hpp>'),
]

def _matches_name_or_dir(path: str) -> bool:
    """
    Quick check by filename or containing directory name.
    """
    if _TEST_DIR_PATTERN.match(path):
        return True
    for pat in _TEST_FILENAME_PATTERNS:
        if pat.match(path):
            return True
    return False

def _matches_content(path: str) -> bool:
    """
    Scan the first few KB of the file for test-framework includes.
    """
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read(2048)
    except Exception:
        return False

    return any(p.search(text) for p in _CONTENT_PATTERNS)

def detect_test_files(project_path: str, content_check: bool = True) -> List[str]:
    """
    Detect C/C++ test files in a project directory.

    This function:
      1. Recursively collects all C/C++ source files.
      2. Filters candidates by filename or directory name conventions.
      3. Optionally confirms by scanning for test-framework includes.

    Args:
        project_path (str): Path to the root of the project.
        content_check (bool): Whether to perform content-based confirmation.

    Returns:
        List[str]: Sorted list of paths to detected test files.
    """
    # Step 1: collect all relevant source files
    try:
        all_files = collect_all_files(project_path)
    except ValueError:
        return []

    # Step 2: filter by name or directory pattern
    candidates = [p for p in all_files if _matches_name_or_dir(p)]

    # Step 3: optional content check
    if content_check:
        candidates = [p for p in candidates if _matches_content(p)]

    return sorted(candidates)