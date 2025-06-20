"""
dependencies_extractor.py

Extracts include-based and build-system-level dependencies from a C++ project.
Supports:
- Parsing #include directives from source/header files
- Differentiating system vs. local includes
- Extracting library names from CMakeLists.txt (basic heuristics)
"""

import os
import re


def collect_all_files(root_dir, extensions=(".cpp", ".hpp", ".h", ".cxx", ".cc", ".c")):
    """
    Recursively collect all source/header files under the root directory.
    """
    files = []
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith(extensions):
                files.append(os.path.join(dirpath, filename))
    return files


def extract_includes_from_file(filepath):
    """
    Extract #include directives from a single C++ file.

    Returns:
        list of include paths, like <iostream>, "utils/logger.h"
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


def classify_includes(includes):
    """
    Classify includes into system headers and local (internal) headers.
    """
    system_headers = []
    local_headers = []
    for inc in includes:
        if "/" in inc or inc.endswith(".h") or inc.endswith(".hpp"):
            local_headers.append(inc)
        else:
            system_headers.append(inc)
    return sorted(set(system_headers)), sorted(set(local_headers))


def extract_cmake_dependencies(project_dir):
    """
    Try to extract CMake dependencies via find_package or target_link_libraries.
    """
    cmake_file = os.path.join(project_dir, "CMakeLists.txt")
    if not os.path.isfile(cmake_file):
        return []

    dependencies = set()
    try:
        with open(cmake_file, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

            # Basic pattern match
            find_packages = re.findall(r"find_package\s*\(\s*([\w\d]+)", content)
            link_libs = re.findall(r"target_link_libraries\s*\([\w\d]+\s+(.+?)\)", content, re.DOTALL)

            dependencies.update(find_packages)

            for lib_block in link_libs:
                for line in lib_block.splitlines():
                    tokens = line.strip().split()
                    for token in tokens:
                        if token.isupper() or token[0].isupper():
                            dependencies.add(token.strip())
    except Exception:
        pass

    return sorted(dependencies)


def extract_repo_dependencies(project_path: str) -> dict:
    """
    Main entry point to extract dependency information from a C++ repository.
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
        "cmake_dependencies": cmake_deps
    }