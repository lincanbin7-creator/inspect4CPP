"""
Unit tests for dependencies_extractor.py.

These tests cover:
- Parsing of `#include` directives in C/C++ files.
- Classification into system vs. local headers.
- Extraction of CMake dependencies via find_package() and target_link_libraries().
- End‐to‐end repository‐wide dependency summary.
"""

import os
import pytest

from inspect4cpp.analyzers.dependencies_extractor import (
    extract_includes_from_file,
    classify_includes,
    extract_cmake_dependencies,
    extract_repo_dependencies,
)

FIXTURES = os.path.realpath(
    os.path.join("test", "test_files", "test_dependencies_extractor")
)


def test_extract_includes_from_file_main():
    """
    main.cpp has both system (<...>) and local ("...") includes.
    """
    path = os.path.join(FIXTURES, "main.cpp")
    includes = extract_includes_from_file(path)
    # debug print
    print("\n[DEBUG] includes from main.cpp:", includes)
    assert "iostream" in includes
    assert "vector" in includes
    assert "local_header.h" in includes
    assert "subdir/util.hpp" in includes


def test_extract_includes_from_file_no_includes():
    """
    no_includes.cpp should yield an empty list.
    """
    path = os.path.join(FIXTURES, "no_includes.cpp")
    includes = extract_includes_from_file(path)
    print("\n[DEBUG] includes from no_includes.cpp:", includes)
    assert includes == []


def test_classify_includes():
    """
    classify_includes should split system vs. local headers correctly.
    """
    mix = ["iostream", "vector", "local_header.h", "subdir/util.hpp"]
    system, local = classify_includes(mix)
    print(f"\n[DEBUG] system={system}, local={local}")
    assert set(system) == {"iostream", "vector"}
    assert set(local) == {"local_header.h", "subdir/util.hpp"}


def test_extract_cmake_dependencies_and_repo_summary(tmp_path, monkeypatch):
    """
    extract_cmake_dependencies should pick up OpenCV and Threads from the CMakeLists.txt.
    extract_repo_dependencies should combine includes + CMake deps.
    """
    # use the real fixtures directory
    cmake_deps = extract_cmake_dependencies(FIXTURES)
    print("\n[DEBUG] CMake dependencies:", cmake_deps)
    assert "OpenCV" in cmake_deps
    assert "Threads" in cmake_deps

    summary = extract_repo_dependencies(FIXTURES)
    print("\n[DEBUG] full repo summary:", summary)
    # external_includes
    assert "iostream" in summary["external_includes"]
    assert "vector" in summary["external_includes"]
    # internal_includes
    assert "local_header.h" in summary["internal_includes"]
    assert "subdir/util.hpp" in summary["internal_includes"]
    # cmake_dependencies
    assert "OpenCV" in summary["cmake_dependencies"]
    assert "Threads" in summary["cmake_dependencies"]
