"""
Self-contained unit tests for `inspect4cpp.analyzers.main_detector.detect_main_functions`.

Design:
- Each test creates its own minimal C/C++ source files inside a temporary directory.
- No external fixture files are required.
- Happy paths and key edge cases are covered.
- The entire test module is skipped gracefully if libclang is unavailable or misconfigured.

Notes about current detector behavior:
- Traversal is limited to the AST subtree under `main()`; bodies of functions called by `main()` are not traversed.
- Return type is not enforced to be `int` and forward declarations are not filtered out.
- Assertions below reflect this behavior. If the implementation later tightens semantics,
  adjust the relevant tests accordingly.
"""

import os
import textwrap
import pytest

# Attempt to import clang. If unavailable, skip the module.
try:
    from clang.cindex import Index
except Exception:  # pragma: no cover
    Index = None

from inspect4cpp.analyzers.main_detector import detect_main_functions


# ------------------------------------------------------------------------------
# Helper utilities
# ------------------------------------------------------------------------------


def write(tmpdir: str, relpath: str, contents: str) -> str:
    """
    Write a file under `tmpdir/relpath` with dedented `contents`.
    Returns the absolute path of the created file.
    """
    abspath = os.path.join(tmpdir, relpath)
    os.makedirs(os.path.dirname(abspath), exist_ok=True)
    with open(abspath, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(contents).lstrip())
    return abspath


def relkey(root: str, abspath: str) -> str:
    """
    Convert an absolute file path to the relative key used by the detector.
    The detector stores keys as os.path.relpath(file, start=project_path).
    """
    return os.path.relpath(abspath, start=root)


# ------------------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def clang_ready():
    """
    Skip the entire test module if libclang is not installed or not configured
    (Index.create() raises in such cases on some systems).
    """
    if Index is None:
        pytest.skip("clang.cindex not installed; skipping tests.")
    try:
        Index.create()
    except Exception as e:
        pytest.skip(f"libclang not configured correctly: {e}")


@pytest.fixture
def project_dir(tmp_path, clang_ready):
    """
    Provide a fresh temporary project directory for each test.
    """
    return str(tmp_path)


# ------------------------------------------------------------------------------
# Core feature tests
# ------------------------------------------------------------------------------


def test_main_with_calls_and_return(project_dir):
    """
    Verifies:
    - 'init' and 'run' appear in called_functions (order is sorted by implementation).
    - has_return is True.
    - Result keys are relative to the project root.
    """
    p = write(
        project_dir,
        "main_with_calls.cpp",
        r"""
        int init(){ return 0; }
        void run(){}

        int main() {
            init();
            run();
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)

    key = relkey(project_dir, p)
    assert key in result, "Result keys must be relative paths."
    feats = result[key][0]["feature"]
    assert set(feats["called_functions"]) == {"init", "run"}
    assert feats["has_return"] is True


def test_main_without_return(project_dir):
    """
    Verifies:
    - 'greet' appears in called_functions.
    - has_return is False (omitted return is allowed in C++).
    """
    p = write(
        project_dir,
        "main_without_return.cpp",
        r"""
        void greet(){}

        int main() {
            greet();
            // no return
        }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key in result
    feats = result[key][0]["feature"]
    assert "greet" in feats["called_functions"]
    assert feats["has_return"] is False


def test_main_uses_argc_argv(project_dir):
    """
    Verifies:
    - variables_used contains 'argc' and 'argv'.
    - has_return is True.

    Some libclang builds do not surface a DECL_REF_EXPR for `argv` when only used
    as an array subscript expression. The no-op `(void)argv;` ensures a reference
    node is present.
    """
    p = write(
        project_dir,
        "main_using_variables.cpp",
        r"""
        #include <cstdio>

        int main(int argc, char** argv) {
            (void)argv;                 // ensure DECL_REF_EXPR("argv") exists
            if (argc > 1) {
                std::printf("%s\n", argv[0]);
            }
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key in result
    feats = result[key][0]["feature"]
    assert "argc" in feats["variables_used"]
    assert "argv" in feats["variables_used"]
    assert feats["has_return"] is True


def test_nested_calls_detected(project_dir):
    """
    Detector traverses only within the body of `main()`.
    - Direct call 'setup' should be present.
    - Indirect call 'run' (inside setup) should not be present.
    """
    p = write(
        project_dir,
        "nested/main_nested_calls.cpp",
        r"""
        void run(){}
        void setup(){ run(); }

        int main() {
            setup();
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key in result
    feats = result[key][0]["feature"]
    assert "setup" in feats["called_functions"]
    assert "run" not in feats["called_functions"]
    assert feats["has_return"] is True


# ------------------------------------------------------------------------------
# Edge cases and robustness
# ------------------------------------------------------------------------------


def test_dedup_and_sorted(project_dir):
    """
    called_functions must be deduplicated and sorted alphabetically by the implementation.
    """
    p = write(
        project_dir,
        "dedup.cpp",
        r"""
        int foo(); int bar();
        int foo(){ return 0; }
        int bar(){ return 0; }

        int main(){
            foo(); bar(); foo(); bar();
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    feats = result[key][0]["feature"]
    assert feats["called_functions"] == ["bar", "foo"]


def test_file_without_main_not_in_result(project_dir):
    """
    Files without a `main` definition must not appear in the result.
    """
    p = write(
        project_dir,
        "no_main.cpp",
        r"""
        int util(){ return 1; }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key not in result


def test_parser_error_is_tolerated(project_dir):
    """
    A syntactically broken file must not cause the entire scan to fail.
    Only the absence of an exception is asserted.
    """
    write(
        project_dir,
        "broken.cpp",
        r"""
        int main( {        // intentionally broken
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)  # should not raise
    assert isinstance(result, dict)


@pytest.mark.parametrize(
    "name,code",
    [
        ("alt_ext.c", "int main(void){ return 0; }"),
        ("alt_ext.cc", "int main(){ return 0; }"),
        ("alt_ext.cxx", "int main(){ return 0; }"),
    ],
)
def test_multiple_extensions_detected(project_dir, name, code):
    """
    The file collector should include .c, .cc, and .cxx extensions.
    """
    p = write(project_dir, name, code)
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key in result
    assert result[key][0]["feature"]["has_return"] is True


def test_call_expr_with_empty_spelling_not_included(project_dir):
    """
    Function-pointer calls may produce CALL_EXPR nodes with empty `spelling` on some
    libclang builds. The detector guards with `if node.spelling:`. An empty string
    must not appear in called_functions.
    """
    p = write(
        project_dir,
        "func_ptr.cpp",
        r"""
        int callee(){ return 0; }
        int main(){
            int (*fp)() = callee;
            fp();                 // may have empty CALL_EXPR.spelling
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    feats = result[key][0]["feature"]
    assert "" not in feats["called_functions"]


def test_declaration_and_definition_collected_but_has_definition_features(project_dir):
    """
    Current implementation does not filter out forward declarations.
    In a file containing both a forward declaration and a definition of `main`,
    at least one recorded entry must reflect the definition (non-empty features).
    """
    p = write(
        project_dir,
        "decl_and_def.cpp",
        r"""
        int main(int argc, char** argv); // forward declaration

        int helper(){ return 0; }

        int main(int argc, char** argv) {
            helper();
            return 0;
        }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key in result
    assert any(
        (
            "helper" in entry["feature"]["called_functions"]
            and entry["feature"]["has_return"]
        )
        for entry in result[key]
    )


def test_void_main_current_behavior(project_dir):
    """
    Current behavior includes `void main()` because return type is not filtered.
    If the implementation later enforces `int` return type, this assertion should be
    revised to expect exclusion instead.
    """
    p = write(
        project_dir,
        "void_main.cpp",
        r"""
        void main() { /* non-standard, intentionally present to document behavior */ }
    """,
    )
    result = detect_main_functions(project_dir)
    key = relkey(project_dir, p)
    assert key in result, "Current behavior includes `void main()`."
