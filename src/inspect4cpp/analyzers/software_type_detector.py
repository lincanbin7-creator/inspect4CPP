"""
Module: software_type_detector

Analyze a repository directory and classify its “software type” as one of:
  - "library": contains library targets or packages without executables
  - "application": defines executables or scripts intended for direct execution
  - "package": language-specific package (e.g., Python package, Node.js package)
  - "script": standalone script files with a shebang (#!/...)
  - "unknown": unable to determine category

Detection is performed via a series of heuristics in priority order:
  1. CMakeLists.txt: look for add_executable → application, add_library → library
  2. Makefile: parse for run targets → application; library-like targets → library
  3. package.json: presence of "bin" field → application; otherwise → package
  4. setup.py or pyproject.toml → package
  5. Top-level .py/.sh files with shebang → script
  6. Fallback → unknown
"""

import os
import re
import json
from typing import Dict

from inspect4cpp.analyzers.build_parser import parse_makefile_project


def classify_repo_type(path: str) -> str:
    """
    Classify the type of a repository based on its file contents.

    Args:
        path (str): Path to the root directory of the repository.

    Returns:
        str: One of ['library', 'application', 'package', 'script', 'unknown'].

    Examples:
        >>> classify_repo_type("/path/to/myapp")
        'application'
        >>> classify_repo_type("/path/to/mylib")
        'library'
        >>> classify_repo_type("/path/to/python_pkg")
        'package'
        >>> classify_repo_type("/path/to/scripts")
        'script'
        >>> classify_repo_type("/path/to/empty")
        'unknown'
    """
    # 1. CMake-based detection
    cmake_file = os.path.join(path, "CMakeLists.txt")
    if os.path.isfile(cmake_file):
        try:
            content = open(cmake_file, encoding="utf-8", errors="ignore").read()
        except Exception:
            content = ""
        if re.search(r"\badd_executable\s*\(", content):
            return "application"
        if re.search(r"\badd_library\s*\(", content):
            return "library"

    # 2. Makefile-based detection
    makefile = os.path.join(path, "Makefile")
    if os.path.isfile(makefile):
        result = parse_makefile_project(path)
        if isinstance(result, dict):
            # If any run targets detected, treat as application
            run_targets = result.get("run", [])
            if run_targets:
                return "application"
            # If library-like targets, treat as library
            targets = result.get("targets", [])
            if any(t.lower().startswith("lib") for t in targets):
                return "library"

    # 3. Node.js package detection
    pkg_json = os.path.join(path, "package.json")
    if os.path.isfile(pkg_json):
        try:
            pkg = json.load(open(pkg_json, encoding="utf-8"))
        except Exception:
            pkg = {}
        # "bin" field indicates an executable CLI package
        if isinstance(pkg, dict) and pkg.get("bin"):
            return "application"
        # Otherwise, Node.js package
        return "package"

    # 4. Python package detection
    if (
        os.path.isfile(os.path.join(path, "setup.py"))
        or os.path.isfile(os.path.join(path, "pyproject.toml"))
    ):
        return "package"

    # 5. Script detection by shebang in top-level .py/.sh files
    try:
        for fname in os.listdir(path):
            ext = os.path.splitext(fname)[1].lower()
            if ext not in (".py", ".sh"):
                continue
            full = os.path.join(path, fname)
            if not os.path.isfile(full):
                continue
            with open(full, encoding="utf-8", errors="ignore") as f:
                first_line = f.readline()
            if first_line.startswith("#!"):
                return "script"
    except Exception:
        pass

    # 6. Fallback
    return "unknown"