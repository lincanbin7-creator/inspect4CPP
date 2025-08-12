"""
Unit tests for inspect4cpp.analyzers.build_parser.

These tests validate that parse_cmake_project() and parse_makefile_project()
correctly extract metadata from CMake and Makefile projects. The tests generate
temporary project structures at runtime, avoiding the need for permanent fixture
files.

Coverage includes:
- Target detection for executables and libraries
- Dependency extraction from find_package / target_link_libraries and -l flags
- Source file detection from build configuration
- Recursive parsing of subdirectories
- Type inference ("package", "library", "unknown")
- Handling of missing build files and duplicate aggregation
"""

from pathlib import Path
import textwrap
import pytest

from inspect4cpp.analyzers.build_parser import (
    parse_cmake_project,
    parse_makefile_project,
)


def write(p: Path, content: str):
    """Helper to create a file with dedented text content."""
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")


# ------------------------------
# CMake tests
# ------------------------------


def test_cmake_basic_exe_and_lib(tmp_path: Path):
    root = tmp_path / "cmake_basic"
    write(
        root / "CMakeLists.txt",
        """
        cmake_minimum_required(VERSION 3.16)
        project(MyProj)
        add_library(mylib src/lib.cpp)
        add_executable(app src/main.cpp)
        target_link_libraries(app PRIVATE mylib)
        """,
    )
    write(root / "src" / "lib.cpp", "// lib")
    write(root / "src" / "main.cpp", "// main")

    meta = parse_cmake_project(str(root))

    assert meta["error"] is None
    assert meta["project_name"] == "MyProj"
    assert set(meta["targets"]) >= {"mylib", "app"}
    assert meta["type"] == "package"
    assert "./app" in meta["run"]
    assert set(meta["source_files"]) >= {"src/lib.cpp", "src/main.cpp"}
    assert "mylib" in meta["dependencies"]
    assert "cmake -S . -B build" in meta["installation"]


def test_cmake_variable_targets_are_ignored(tmp_path: Path):
    root = tmp_path / "cmake_var"
    write(
        root / "CMakeLists.txt",
        """
        project(VarNames)
        set(APP_NAME myexe)
        add_executable(${APP_NAME} src/main.cpp) # variable name should be ignored
        add_library(staticlib src/a.c)
        """,
    )
    write(root / "src" / "main.cpp", "// main")
    write(root / "src" / "a.c", "// c file")

    meta = parse_cmake_project(str(root))
    assert "staticlib" in meta["targets"]
    assert "myexe" not in meta["targets"]
    assert meta["type"] == "library"
    assert meta["run"] == []


def test_cmake_dependencies_and_find_package(tmp_path: Path):
    root = tmp_path / "cmake_deps"
    write(
        root / "CMakeLists.txt",
        """
        project(DepsProj)
        find_package(Boost REQUIRED)
        find_package(fmt)
        add_library(core src/core.cpp)
        add_executable(tool src/tool.cpp)
        target_link_libraries(tool PRIVATE Boost::boost fmt::fmt core)
        """,
    )
    write(root / "src" / "core.cpp", "// core")
    write(root / "src" / "tool.cpp", "// tool")

    meta = parse_cmake_project(str(root))
    for dep in ["Boost", "fmt", "Boost::boost", "fmt::fmt", "core"]:
        assert dep in meta["dependencies"]


def test_cmake_recurses_subdirectories(tmp_path: Path):
    root = tmp_path / "cmake_subdir"
    write(
        root / "CMakeLists.txt",
        """
        project(Top)
        add_subdirectory(lib)
        add_executable(top_app main.cpp)
        target_link_libraries(top_app PRIVATE mylib)
        """,
    )
    write(root / "main.cpp", "// top main")
    write(
        root / "lib" / "CMakeLists.txt",
        """
        add_library(mylib src/mylib.cpp)
        """,
    )
    write(root / "lib" / "src" / "mylib.cpp", "// lib impl")

    meta = parse_cmake_project(str(root))
    assert set(meta["targets"]) >= {"top_app", "mylib"}
    assert "lib/src/mylib.cpp" in meta["source_files"] or "src/mylib.cpp" in " ".join(
        meta["source_files"]
    )
    assert "./top_app" in meta["run"]
    assert meta["type"] == "package"


def test_cmake_no_file_emits_warning(tmp_path: Path):
    root = tmp_path / "nocmake"
    root.mkdir(parents=True, exist_ok=True)
    meta = parse_cmake_project(str(root))
    assert any("CMakeLists.txt not found" in w for w in meta["warnings"])
    assert meta["type"] == "unknown"
    assert meta["error"] is None


# ------------------------------
# Makefile tests
# ------------------------------


def test_makefile_basic_targets_and_run(tmp_path: Path):
    root = tmp_path / "make_basic"
    write(
        root / "Makefile",
        r"""
        CC = g++
        all: app libstuff.a

        app: main.o util.o
        	$(CC) main.o util.o -o app

        clean:
        	rm -f app *.o

        main.o: main.cpp
        	$(CC) -c main.cpp

        util.o: util.cpp
        	$(CC) -c util.cpp
        """,
    )
    write(root / "main.cpp", "// main")
    write(root / "util.cpp", "// util")

    meta = parse_makefile_project(str(root))

    assert meta["error"] is None
    assert "app" in meta["targets"]
    assert "./app" in meta["run"]
    assert meta["type"] == "package"
    assert set(meta["source_files"]) >= {"main.cpp", "util.cpp"}


def test_makefile_library_type_detection(tmp_path: Path):
    root = tmp_path / "make_lib"
    write(
        root / "Makefile",
        r"""
        CC = gcc
        libmath.a: math.o
        	ar rcs libmath.a math.o

        math.o: math.c
        	$(CC) -c math.c
        """,
    )
    write(root / "math.c", "/* c impl */")

    meta = parse_makefile_project(str(root))
    assert meta["run"] == []
    assert meta["type"] == "library"
    assert "libmath.a" in meta["targets"]


def test_makefile_dependencies_flags_and_sources(tmp_path: Path):
    root = tmp_path / "make_deps"
    write(
        root / "Makefile",
        r"""
        CC = g++
        CXXFLAGS = -O2
        LDLIBS = -lpthread -lssl
        app: a.o b.o
        	$(CC) a.o b.o -o app $(LDLIBS)

        a.o: a.cpp
        	$(CC) -c a.cpp
        b.o: b.cc
        	$(CC) -c b.cc
        """,
    )
    write(root / "a.cpp", "// a")
    write(root / "b.cc", "// b")

    meta = parse_makefile_project(str(root))
    assert set(meta["dependencies"]) >= {"pthread", "ssl"}
    assert set(meta["source_files"]) >= {"a.cpp", "b.cc"}
    assert "./app" in meta["run"]


def test_makefile_recurses_subdir(tmp_path: Path):
    root = tmp_path / "make_subdir"
    write(
        root / "Makefile",
        r"""
        all: app
        app:
        	echo building app

        $(MAKE) -C sub
        """,
    )
    write(
        root / "sub" / "Makefile",
        r"""
        CC = g++
        tool: sub.o
        	$(CC) sub.o -o tool

        sub.o: sub.cpp
        	$(CC) -c sub.cpp
        """,
    )
    write(root / "sub" / "sub.cpp", "// sub")

    meta = parse_makefile_project(str(root))
    assert "tool" in meta["targets"]
    assert "./tool" in meta["run"]
    assert meta["type"] in ("package", "unknown")


def test_makefile_no_file_emits_warning(tmp_path: Path):
    root = tmp_path / "nomake"
    root.mkdir(parents=True, exist_ok=True)
    meta = parse_makefile_project(str(root))
    assert any("Makefile not found" in w for w in meta["warnings"])
    assert meta["type"] == "unknown"
    assert meta["error"] is None


def test_duplicate_aggregation_no_duplicates(tmp_path: Path):
    root = tmp_path / "cmake_dups"
    write(
        root / "CMakeLists.txt",
        """
        project(Dups)
        add_subdirectory(a)
        add_subdirectory(b)
        """,
    )
    write(
        root / "a" / "CMakeLists.txt",
        """
        add_library(common src/common.cpp)
        """,
    )
    write(
        root / "b" / "CMakeLists.txt",
        """
        add_executable(app src/main.cpp)
        target_link_libraries(app PRIVATE common)
        """,
    )
    write(root / "a" / "src" / "common.cpp", "// impl")
    write(root / "b" / "src" / "main.cpp", "// main")

    meta = parse_cmake_project(str(root))
    assert meta["targets"].count("common") == 1
    assert meta["targets"].count("app") == 1
    assert meta["run"].count("./app") == 1
