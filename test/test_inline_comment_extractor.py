"""
Unit tests for `inline_comment_extractor.py`.

Coverage highlights
-------------------
- Extracts comments for: class, struct, free function, method, constructor.
- Mixed comment styles: ///, /** ... */, /*! ... */.
- Location formatting behavior with and without base_dir.
- Multiple files aggregated; header included via clang_args include path.
- Anonymous and no-comment declarations are ignored.
- Parser error tolerance (one bad file does not break others).
"""

import os
import re
import textwrap
import pytest

# Skip gracefully if libclang is not available or misconfigured.
try:
    from clang.cindex import Index
except Exception:  # pragma: no cover
    Index = None

# Import the module under test
from inspect4cpp.analyzers.inline_comment_extractor import (
    extract_comments_from_files,
)

# --------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------


def write(tmpdir: str, relpath: str, contents: str) -> str:
    """Create file under tmpdir/relpath with dedented contents and return its absolute path."""
    abspath = os.path.join(tmpdir, relpath)
    os.makedirs(os.path.dirname(abspath), exist_ok=True)
    with open(abspath, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(contents).lstrip())
    return abspath


def has_entry(entries, *, kind: str, name: str, comment_substr: str = "") -> bool:
    """
    Check whether an entry with the given kind and name exists.
    Optionally check that `comment_substr` appears in its comment.
    """
    for e in entries:
        if e.get("type") == kind and e.get("name") == name:
            if comment_substr and comment_substr not in e.get("comment", ""):
                continue
            return True
    return False


def get_location(entries, *, kind: str, name: str) -> str:
    """Return the location string for the first matching entry."""
    for e in entries:
        if e.get("type") == kind and e.get("name") == name:
            return e.get("location", "")
    return ""


# --------------------------------------------------------------------
# Fixtures
# --------------------------------------------------------------------


@pytest.fixture(scope="module")
def clang_ready():
    """Skip the entire test module if libclang is not installed or not configured."""
    if Index is None:
        pytest.skip("clang.cindex not installed; skipping tests.")
    try:
        Index.create()
    except Exception as e:
        pytest.skip(f"libclang not configured correctly: {e}")


@pytest.fixture
def project_dir(tmp_path, clang_ready):
    """Provide a fresh temporary project directory per test."""
    return str(tmp_path)


# --------------------------------------------------------------------
# Core extraction scenarios
# --------------------------------------------------------------------


def test_extracts_class_struct_function_method_constructor(project_dir):
    """
    Ensure extraction from a single TU covering:
    - class declaration with doc,
    - struct declaration with doc,
    - free function with doc,
    - class method with doc,
    - constructor with doc.
    """
    p = write(
        project_dir,
        "mixed.cpp",
        r"""
        /// Class doc
        class Foo {
        public:
            /*! Ctor doc */
            Foo(){}

            /** Method doc */
            void bar(){}
        };

        /** Struct doc */
        struct Baz {
            int x;
        };

        /// Function doc
        int qux() { return 42; }
    """,
    )

    entries = extract_comments_from_files([p], clang_args=[], base_dir=project_dir)

    assert has_entry(entries, kind="class_decl", name="Foo", comment_substr="Class doc")
    assert has_entry(entries, kind="constructor", name="Foo", comment_substr="Ctor doc")
    assert has_entry(
        entries, kind="cxx_method", name="bar", comment_substr="Method doc"
    )
    assert has_entry(
        entries, kind="struct_decl", name="Baz", comment_substr="Struct doc"
    )
    assert has_entry(
        entries, kind="function_decl", name="qux", comment_substr="Function doc"
    )


def test_location_formatting_relative_vs_basename(project_dir):
    """
    When base_dir is provided, `location` should use a path relative to base_dir.
    When base_dir is empty, `location` should use only the basename.
    """
    p = write(
        project_dir,
        "locs/one.cpp",
        r"""
        /// Hello
        int hello(){ return 0; }
    """,
    )

    # With base_dir -> relative path
    entries_rel = extract_comments_from_files([p], clang_args=[], base_dir=project_dir)
    loc_rel = get_location(entries_rel, kind="function_decl", name="hello")
    assert loc_rel.startswith(os.path.relpath(p, start=project_dir) + ":")

    # Without base_dir -> basename only
    entries_base = extract_comments_from_files([p], clang_args=[], base_dir="")
    loc_base = get_location(entries_base, kind="function_decl", name="hello")
    assert loc_base.startswith(os.path.basename(p) + ":")

    # Both should end with ":<line>"
    assert re.search(r":\d+$", loc_rel)
    assert re.search(r":\d+$", loc_base)


def test_multiple_files_are_aggregated(project_dir):
    """
    Entries from multiple source files should be aggregated into a single list.
    """
    p1 = write(
        project_dir,
        "a.cpp",
        r"""
        /// A doc
        int A(){ return 0; }
    """,
    )
    p2 = write(
        project_dir,
        "b.cpp",
        r"""
        /** B doc */
        int B(){ return 0; }
    """,
    )

    entries = extract_comments_from_files([p1, p2], clang_args=[], base_dir=project_dir)
    assert has_entry(entries, kind="function_decl", name="A", comment_substr="A doc")
    assert has_entry(entries, kind="function_decl", name="B", comment_substr="B doc")


def test_anonymous_and_no_comment_decls_are_ignored(project_dir):
    """
    Anonymous declarations (node.spelling empty) and declarations without raw_comment
    should not be included.
    """
    p = write(
        project_dir,
        "anon_none.cpp",
        r"""
        /// Anonymous struct comment (should not appear because no name)
        struct { int y; } GlobalAnon;

        // No doc for this function (should not appear)
        int nodoc(){ return 0; }

        /** Proper doc */
        int withdoc(){ return 1; }
    """,
    )

    entries = extract_comments_from_files([p], clang_args=[], base_dir=project_dir)

    # Ensure only the documented, named function is present.
    assert not has_entry(entries, kind="struct_decl", name="")
    assert not has_entry(entries, kind="function_decl", name="nodoc")
    assert has_entry(
        entries, kind="function_decl", name="withdoc", comment_substr="Proper doc"
    )


def test_various_comment_styles(project_dir):
    """
    Extraction should work for different Doxygen-like comment styles:
    - triple slash `///`
    - C-style block `/** ... */`
    - C-style block with exclamation `/*! ... */`
    """
    p = write(
        project_dir,
        "styles.cpp",
        r"""
        /// Style 1
        int s1(){ return 0; }

        /** Style 2 */
        int s2(){ return 0; }

        /*! Style 3 */
        int s3(){ return 0; }
    """,
    )

    entries = extract_comments_from_files([p], clang_args=[], base_dir=project_dir)
    assert has_entry(entries, kind="function_decl", name="s1", comment_substr="Style 1")
    assert has_entry(entries, kind="function_decl", name="s2", comment_substr="Style 2")
    assert has_entry(entries, kind="function_decl", name="s3", comment_substr="Style 3")


# --------------------------------------------------------------------
# Robustness and clang_args behavior
# --------------------------------------------------------------------


def test_parser_error_is_tolerated(project_dir):
    """
    A broken file should not cause the entire extraction to fail.
    Entries from valid files must still be returned.
    """
    broken = write(
        project_dir,
        "broken.cpp",
        r"""
        /// Broken file
        int main( {  // syntax error
            return 0;
        }
    """,
    )
    ok = write(
        project_dir,
        "ok.cpp",
        r"""
        /// OK
        int ok(){ return 0; }
    """,
    )

    # Should not raise; at least the OK entry must be present.
    entries = extract_comments_from_files(
        [broken, ok], clang_args=[], base_dir=project_dir
    )
    assert has_entry(entries, kind="function_decl", name="ok", comment_substr="OK")


def test_includes_via_clang_args_and_header_entries_are_captured(project_dir):
    """
    When a header is included by a .cpp and the include path is provided via clang_args,
    declarations defined in the header with documentation should be extracted.
    Returned `location` should reference the header file path.
    """
    # Header with documented declarations
    h = write(
        project_dir,
        "include/mylib.hpp",
        r"""
        /// Header struct doc
        struct HeaderS { int v; };

        /// Header function doc
        inline int header_fn(){ return 7; }
    """,
    )

    # CPP that includes the header
    cpp = write(
        project_dir,
        "src/use_header.cpp",
        r"""
        #include "mylib.hpp"
        int touch(){ return header_fn(); }
    """,
    )

    # Provide include path via clang_args
    entries = extract_comments_from_files(
        [cpp],
        clang_args=["-I", os.path.join(project_dir, "include")],
        base_dir=project_dir,
    )

    # Both header declarations should be present with locations pointing to the header.
    assert has_entry(
        entries, kind="struct_decl", name="HeaderS", comment_substr="Header struct doc"
    )
    assert has_entry(
        entries,
        kind="function_decl",
        name="header_fn",
        comment_substr="Header function doc",
    )

    loc_s = get_location(entries, kind="struct_decl", name="HeaderS")
    loc_f = get_location(entries, kind="function_decl", name="header_fn")
    rel_h = os.path.relpath(h, start=project_dir)

    assert loc_s.startswith(rel_h + ":")
    assert loc_f.startswith(rel_h + ":")


def test_methods_and_constructors_are_detected(project_dir):
    """
    Ensure both CXX methods and constructors are captured with their comments.
    """
    p = write(
        project_dir,
        "class_methods.cpp",
        r"""
        /// Widget class
        class Widget {
        public:
            /** Constructor docs */
            Widget(){}

            /// Do work docs
            void DoWork(){}
        };
    """,
    )

    entries = extract_comments_from_files([p], clang_args=[], base_dir=project_dir)

    assert has_entry(
        entries, kind="class_decl", name="Widget", comment_substr="Widget class"
    )
    assert has_entry(
        entries, kind="constructor", name="Widget", comment_substr="Constructor docs"
    )
    assert has_entry(
        entries, kind="cxx_method", name="DoWork", comment_substr="Do work docs"
    )
