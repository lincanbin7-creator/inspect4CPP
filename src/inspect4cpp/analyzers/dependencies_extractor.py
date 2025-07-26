"""
dependencies_extractor.py
================================================================

This module statically analyses a C++ project to extract information about its
header and build-time dependencies. It parses `#include` directives from source files
and scans `CMakeLists.txt` files to discover linked libraries and external packages.

Features
--------
- Extracts all `#include` directives from C/C++ source and header files
- Classifies includes as:
    - External/system headers (e.g. `<iostream>`)
    - Internal/project headers (e.g. `"utils/logger.h"`)
- Parses CMake configuration to identify:
    - Packages used via `find_package(...)`
    - Linked libraries from `target_link_libraries(...)`

Returned Data Structure
-----------------------
The main function `extract_repo_dependencies(project_path)` returns a dictionary:
    {
        "external_includes": [str],  # System headers
        "internal_includes": [str],  # Local headers from the project
        "cmake_dependencies": [str]  # CMake package/library dependencies
    }
"""

import os
import re
from typing import List, Tuple, Dict
from inspect4cpp.utils.file_utils import collect_all_files


def extract_includes_from_file(filepath: str) -> List[str]:
    """
    Extract `#include` directives from a single C/C++ file.

    Args:
        filepath (str): Absolute or relative path to the C/C++ file.

    Returns:
        List[str]: A list of header names included in the file,
                   such as ['iostream', 'utils/logger.h'].
    """
    includes = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line.startswith("#include"):
                    match = re.match(r'#include\s+[<"](.+?)[>"]', line)
                    if match:
                        includes.append(match.group(1))
    except Exception:
        pass  # Skip unreadable files
    return includes


def classify_includes(includes: List[str]) -> Tuple[List[str], List[str]]:
    """
    Classify include directives into system headers and project-local headers.

    Args:
        includes (List[str]): List of header paths or names collected from source files.

    Returns:
        Tuple[List[str], List[str]]: A tuple where the first element is a list of system headers
                                     (e.g., 'iostream') and the second is local headers
                                     (e.g., 'my_project/utils.h').
    """
    system_headers = []
    local_headers = []
    for inc in includes:
        if "/" in inc or inc.endswith(".h") or inc.endswith(".hpp"):
            local_headers.append(inc)
        else:
            system_headers.append(inc)
    return sorted(set(system_headers)), sorted(set(local_headers))


def extract_cmake_dependencies(project_dir: str) -> List[str]:
    """
    Extracts external dependency names from a project's CMakeLists.txt.

    This function looks for `find_package()` and `target_link_libraries()` directives.

    Args:
        project_dir (str): Path to the root of the C++ project.

    Returns:
        List[str]: A sorted list of dependency names (e.g., ['Boost', 'OpenCV']).
    """
    cmake_file = os.path.join(project_dir, "CMakeLists.txt")
    if not os.path.isfile(cmake_file):
        return []

    dependencies = set()
    try:
        with open(cmake_file, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

            # Match find_package(Foo REQUIRED) or find_package(Foo)
            find_packages = re.findall(r"find_package\s*\(\s*([\w\d]+)", content)
            dependencies.update(find_packages)

            # Match target_link_libraries(...)
            link_libs = re.findall(
                r"target_link_libraries\s*\([\w\d]+\s+(.+?)\)", content, re.DOTALL
            )
            for lib_block in link_libs:
                for line in lib_block.splitlines():
                    tokens = line.strip().split()
                    for token in tokens:
                        if token.isupper() or token[0].isupper():
                            dependencies.add(token.strip())
    except Exception:
        pass

    return sorted(dependencies)


def extract_repo_dependencies(project_path: str) -> Dict[str, List[str]]:
    """
    Extract dependency metadata from a C++ project directory.

    This function analyzes all C/C++ source files to extract:
    - All `#include` headers
    - System vs. local header classification
    - External library dependencies from CMake

    Args:
        project_path (str): Path to the root directory of the project.

    Returns:
        Dict[str, List[str]]: A dictionary with the following structure:
            {
                "external_includes": [...],  # system headers
                "internal_includes": [...],  # local/project headers
                "cmake_dependencies": [...]  # cmake library names
            }
    """
    cpp_files = collect_all_files(project_path)
    all_includes = []
    for file in cpp_files:
        includes = extract_includes_from_file(file)
        all_includes.extend(includes)

    system_headers, local_headers = classify_includes(all_includes)
    cmake_deps = extract_cmake_dependencies(project_path)

    return {
        "external_includes": system_headers,
        "internal_includes": local_headers,
        "cmake_dependencies": cmake_deps,
    }
