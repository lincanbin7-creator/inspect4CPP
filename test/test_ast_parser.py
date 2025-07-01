"""
Unit tests for ast_parser.py functionality.

Covers:
- parse_cpp_file behavior on valid, comment-only, and syntax-error C++ sources.
- parse_multiple_cpp_files batch functionality.
- Error handling for nonexistent files.
- Smoke tests for print_ast and get_source_segment.
- Validation of libclang path detection logic.
"""

import os
import subprocess
import pytest
from inspect4cpp.analyzers import ast_parser

# Directory containing test C++ source files
TEST_DIR = os.path.join("test", "test_files", "test_ast_parser")

# List of C++ files to test, including edge cases
CPP_FILES = [
    "multiple_classes.cpp",
    "namespace.cpp",
    "nested_structs.cpp",
    "no_main.cpp",
    "template.cpp",
    "comments_only.cpp",
    "syntax_error.cpp",
]

# Clang arguments for parsing
CLANG_ARGS = [
    "-std=c++17",
    "-isystem", "/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1",
    "-isystem", "/Library/Developer/CommandLineTools/usr/lib/clang/17/include",
    "-isystem", "/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include",
]

@pytest.mark.parametrize("filename", CPP_FILES)
def test_parse_cpp_file_success_and_failure(filename):
    """
    parse_cpp_file should return success=True and a valid TU for well-formed files,
    and success=False plus diagnostics for files with syntax errors.
    """
    path = os.path.join(TEST_DIR, filename)
    result = ast_parser.parse_cpp_file(path, clang_args=CLANG_ARGS)

    # Print diagnostics for debugging if any
    if result["diagnostics"]:
        print(f"\nDiagnostics for {filename}:")
        for diag in result["diagnostics"]:
            print("  ", diag)

    if "syntax_error" in filename:
        # Expect failure and non-empty diagnostics
        assert not result["success"], f"{filename} should fail to parse"
        assert result["diagnostics"], f"{filename} should have diagnostics"
    else:
        # Expect success and a non-null TranslationUnit
        assert result["success"], f"{filename} should parse successfully"
        assert result["tu"] is not None, f"{filename} should return a TU"

def test_parse_multiple_cpp_files_batch_success():
    """
    parse_multiple_cpp_files should behave like parse_cpp_file per-file,
    returning a dict mapping paths to results.
    """
    paths = [os.path.join(TEST_DIR, f) for f in CPP_FILES]
    results = ast_parser.parse_multiple_cpp_files(paths, clang_args=CLANG_ARGS)

    assert isinstance(results, dict)
    assert len(results) == len(CPP_FILES)

    for path, result in results.items():
        filename = os.path.basename(path)
        if "syntax_error" in filename:
            assert not result["success"], f"{filename} should fail in batch"
            assert result["diagnostics"], f"{filename} should have diagnostics in batch"
        else:
            assert result["success"], f"{filename} should succeed in batch"
            assert result["tu"] is not None, f"{filename} should return a TU in batch"

def test_parse_nonexistent_file_raises():
    """
    parse_cpp_file should raise FileNotFoundError when the source file does not exist.
    """
    with pytest.raises(FileNotFoundError):
        ast_parser.parse_cpp_file("nonexistent_file.cpp", clang_args=CLANG_ARGS)

def test_print_ast_smoke():
    """
    print_ast should execute without throwing, given a valid TranslationUnit.
    """
    path = os.path.join(TEST_DIR, "multiple_classes.cpp")
    result = ast_parser.parse_cpp_file(path, clang_args=CLANG_ARGS)
    tu = result["tu"]
    ast_parser.print_ast(tu.cursor, max_depth=1)

def test_get_source_segment_contains_class_declaration():
    """
    get_source_segment should return the source text for a CLASS_DECL node.
    """
    path = os.path.join(TEST_DIR, "multiple_classes.cpp")
    result = ast_parser.parse_cpp_file(path, clang_args=CLANG_ARGS)
    tu = result["tu"]

    # Locate the Animal class declaration
    animal_node = next(
        (n for n in tu.cursor.get_children()
         if n.kind.name == "CLASS_DECL" and n.spelling == "Animal"),
        None
    )
    assert animal_node is not None, "Animal class not found in AST"

    snippet = ast_parser.get_source_segment(animal_node)
    assert "class Animal" in snippet, f"Expected 'class Animal' in snippet, got: {snippet}"

def test_get_libclang_path_env(monkeypatch, tmp_path):
    """
    get_libclang_path should respect the LIBCLANG_PATH environment variable if set.
    """
    fake_lib = tmp_path / "fake_libclang.dylib"
    fake_lib.write_text("dummy")
    monkeypatch.setenv("LIBCLANG_PATH", str(fake_lib))
    assert ast_parser.get_libclang_path() == str(fake_lib)

def test_guess_libclang_path_failure(monkeypatch):
    """
    guess_libclang_path should raise RuntimeError on unsupported OS / missing libs.
    """
    monkeypatch.delenv("LIBCLANG_PATH", raising=False)
    # Simulate pkg-config failure
    monkeypatch.setattr(ast_parser.subprocess, "check_output",
                        lambda *args, **kwargs: (_ for _ in ()).throw(subprocess.CalledProcessError(1, args[0])))
    # Simulate find_library returning None
    monkeypatch.setattr(ast_parser.ctypes.util, "find_library", lambda name: None)
    # Force an unsupported OS
    monkeypatch.setattr(ast_parser.platform, "system", lambda: "ImaginaryOS")
    monkeypatch.setattr(ast_parser.platform, "machine", lambda: "x86_64")

    with pytest.raises(RuntimeError):
        ast_parser.guess_libclang_path()