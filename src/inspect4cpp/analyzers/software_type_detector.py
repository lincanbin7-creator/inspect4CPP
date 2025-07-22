"""
Module: software_type_detector

Classify a repository as one of:
  - "library": contains library targets or packages without executables
  - "application": defines executables or scripts intended for direct execution
  - "package": language-specific package (e.g., Python package, Node.js package)
  - "script": standalone script files with a shebang (#!/...)
  - "unknown": unable to determine category

Heuristics (in order of priority):
  1. CMakeLists.txt: check for add_executable or add_library
  2. Makefile: parse for run or library-style targets
  3. package.json: bin field or general structure
  4. setup.py / pyproject.toml: Python package
  5. Top-level .py or .sh scripts with shebang
  6. Fallback to unknown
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
        filename (str): Target file name to locate.

    Returns:
        str | None: Absolute path to the found file, or None if not found.
    """
    for dirpath, _, files in os.walk(root):
        if filename in files:
            return os.path.join(dirpath, filename)
    return None


def classify_repo_type(path: str) -> str:
    """
    Classify the type of a repository based on content heuristics.

    Args:
        path (str): Path to the root of the repository.

    Returns:
        str: One of ['application', 'library', 'package', 'script', 'unknown']
    """
    # 1. CMakeLists.txt → application or library
    cmake_path = find_file_recursive(path, "CMakeLists.txt")
    if cmake_path:
        try:
            content = open(cmake_path, encoding="utf-8", errors="ignore").read()
        except Exception:
            content = ""
        if re.search(r"\badd_executable\s*\(", content):
            return "application"
        if re.search(r"\badd_library\s*\(", content):
            return "library"

    # 2. Makefile → application or library
    makefile_path = find_file_recursive(path, "Makefile")
    if makefile_path:
        result = parse_makefile_project(os.path.dirname(makefile_path))
        if isinstance(result, dict):
            run_targets = result.get("run", [])
            if run_targets:
                return "application"
            targets = result.get("targets", [])
            if any(t.lower().startswith("lib") for t in targets):
                return "library"

    # 3. Node.js → package or application
    pkg_path = find_file_recursive(path, "package.json")
    if pkg_path:
        try:
            pkg = json.load(open(pkg_path, encoding="utf-8"))
        except Exception:
            pkg = {}
        if isinstance(pkg, dict) and pkg.get("bin"):
            return "application"
        return "package"

    # 4. Python package detection
    if find_file_recursive(path, "setup.py") or find_file_recursive(path, "pyproject.toml"):
        return "package"

    # 5. Script: .py or .sh with shebang in top-level
    try:
        for dirpath, _, files in os.walk(path):
            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                if ext not in (".py", ".sh"):
                    continue
                full_path = os.path.join(dirpath, fname)
                try:
                    with open(full_path, encoding="utf-8", errors="ignore") as f:
                        first_line = f.readline()
                    if first_line.startswith("#!"):
                        return "script"
                except Exception:
                    continue
    except Exception:
        pass

    # 6. Fallback
    return "unknown"


def detect_software_type(path: str) -> Dict[str, str]:
    """
    Wrapper for classifying and returning software type as a dictionary.

    Args:
        path (str): Path to the repository.

    Returns:
        dict: Example: {"type": "application"}
    """
    return {"type": classify_repo_type(path)}