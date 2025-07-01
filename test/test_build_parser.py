"""
Unit tests for build_parser.py.

These tests validate metadata extraction from CMake and Makefile-based C++ projects.

Test coverage includes:
- Detection of project type (package/library/unknown)
- Parsing CMakeLists.txt and Makefile structures
- Extraction of executables, targets, source files, and dependencies
- Fallback behavior when build files are missing
"""

import os
import tempfile
import textwrap
from inspect4cpp.analyzers.build_parser import parse_cmake_project, parse_makefile_project


def write_file(path: str, content: str):
    """
    Helper function to write dedented content to a file.
    
    Args:
        path (str): File path to write.
        content (str): Multiline string content to write.
    """
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content))


def test_parse_cmake_project_detects_executable():
    """
    CMake project defining an executable and linking dependencies should be parsed correctly.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        write_file(os.path.join(tmpdir, "CMakeLists.txt"), """
            cmake_minimum_required(VERSION 3.10)
            project(MyApp)
            add_executable(my_app main.cpp util.cpp)
            find_package(OpenCV)
            target_link_libraries(my_app opencv_core)
        """)

        result = parse_cmake_project(tmpdir)
        assert result["type"] == "package"
        assert result["project_name"] == "MyApp"
        assert "./my_app" in result["run"]
        assert set(result["source_files"]) >= {"main.cpp", "util.cpp"}
        assert "OpenCV" in result["dependencies"]
        assert "opencv_core" in result["dependencies"]


def test_parse_cmake_project_with_library_only():
    """
    CMake project defining only a library should be classified as a library with no run targets.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        write_file(os.path.join(tmpdir, "CMakeLists.txt"), """
            project(MyLib)
            add_library(mylib STATIC lib.cpp)
        """)

        result = parse_cmake_project(tmpdir)
        assert result["type"] == "library"
        assert result["project_name"] == "MyLib"
        assert result["run"] == []
        assert "lib.cpp" in result["source_files"]


def test_parse_makefile_project_basic():
    """
    Makefile using g++ to compile a binary target should be detected as a package.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        write_file(os.path.join(tmpdir, "Makefile"), """
            all: mytool

            mytool: main.o utils.o
            \tg++ main.o utils.o -o mytool -lm

            clean:
            \trm -f *.o mytool
        """)

        result = parse_makefile_project(tmpdir)
        assert result["type"] == "package"
        assert "./mytool" in result["run"]
        assert "m" in result["dependencies"]
        assert set(result["targets"]) >= {"mytool", "clean"}


def test_parse_cmake_project_missing_file():
    """
    If no CMakeLists.txt is found, fallback metadata and warning should be returned.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        result = parse_cmake_project(tmpdir)
        assert result["project_name"] == "UNKNOWN"
        assert "CMakeLists.txt not found." in result["warnings"]
        assert result["type"] == "unknown"


def test_parse_makefile_project_missing_file():
    """
    If no Makefile is present, fallback metadata and warning should be returned.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        result = parse_makefile_project(tmpdir)
        assert result["installation"] == "make"
        assert "Makefile not found." in result["warnings"]
        assert result["type"] == "unknown"