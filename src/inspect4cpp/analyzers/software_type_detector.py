"""
software_type_detector.py
=====================================================================================

This module attempts to determine the type of a software project using static analysis
of common build/configuration files and script metadata.

Supported Classification Types:
-------------------------------
- "application" : Project defines executables (e.g., via CMake, Makefile, or package.json `bin`)
- "library"     : Contains library targets or modules, not intended for direct execution
- "package"     : Structured package in a specific language (e.g., Python, Node.js)
- "script"      : Standalone script(s) with shebang (e.g., .py, .sh)
- "unknown"     : Type could not be determined with available heuristics

Heuristics Applied (in order):
------------------------------
1. **CMakeLists.txt**: Detects `add_executable()` or `add_library()`
2. **Makefile**: Parses targets (using `inspect4cpp` Makefile parser)
3. **package.json**: Checks for `bin` entry (Node.js apps) or treats as package
4. **Python metadata**: Presence of `setup.py` or `pyproject.toml`
5. **Script shebang**: Files with `#!` in `.py` or `.sh`
6. Fallback: returns "unknown"
"""

import os
import re
import json
from typing import Dict, Optional
from inspect4cpp.analyzers.build_parser import parse_makefile_project


def find_file_recursive(root: str, filename: str) -> Optional[str]:
    """
    Recursively search for a file by name starting from root directory.

    Args:
        root (str): Root directory to search from.
        filename (str): File name to find.

    Returns:
        str | None: Full path to the file if found, else None.
    """
    for dirpath, _, files in os.walk(root):
        if filename in files:
            return os.path.join(dirpath, filename)
    return None


def classify_repo_type(path: str) -> str:
    """
    Determine the type of a software project using file heuristics.

    Args:
        path (str): Path to the root directory of the project.

    Returns:
        str: One of ['application', 'library', 'package', 'script', 'unknown']
    """
    # 1. Detect CMake-based build system
    cmake_path = find_file_recursive(path, "CMakeLists.txt")
    if cmake_path:
        try:
            content = open(cmake_path, encoding="utf-8", errors="ignore").read()
            if re.search(r"\badd_executable\s*\(", content):
                return "application"
            if re.search(r"\badd_library\s*\(", content):
                return "library"
        except Exception:
            pass

    # 2. Detect Makefile-based build system
    makefile_path = find_file_recursive(path, "Makefile")
    if makefile_path:
        try:
            result = parse_makefile_project(os.path.dirname(makefile_path))
            if isinstance(result, dict):
                if result.get("run"):
                    return "application"
                targets = result.get("targets", [])
                if any(t.lower().startswith("lib") for t in targets):
                    return "library"
        except Exception:
            pass

    # 3. Detect Node.js package
    pkg_path = find_file_recursive(path, "package.json")
    if pkg_path:
        try:
            pkg = json.load(open(pkg_path, encoding="utf-8"))
            if isinstance(pkg, dict) and pkg.get("bin"):
                return "application"
            return "package"
        except Exception:
            return "package"

    # 4. Detect Python package
    if find_file_recursive(path, "setup.py") or find_file_recursive(
        path, "pyproject.toml"
    ):
        return "package"

    # 5. Detect standalone scripts by shebang
    for dirpath, _, files in os.walk(path):
        for fname in files:
            if os.path.splitext(fname)[1].lower() not in (".py", ".sh"):
                continue
            full_path = os.path.join(dirpath, fname)
            try:
                with open(full_path, encoding="utf-8", errors="ignore") as f:
                    first_line = f.readline()
                    if first_line.startswith("#!"):
                        return "script"
            except Exception:
                continue

    # 6. Unknown type
    return "unknown"


def detect_software_type(path: str) -> Dict[str, str]:
    """
    Return detected software type in dictionary format.

    Args:
        path (str): Root path of the project.

    Returns:
        dict: e.g., {"type": "library"}
    """
    return {"type": classify_repo_type(path)}
