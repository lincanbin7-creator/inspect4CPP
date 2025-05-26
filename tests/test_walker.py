import os
import pytest
from clang.cindex import CursorKind
from inspect4cpp.analyzers.ast_parser import parse_cpp_file
from inspect4cpp.analyzers.walker import walk
from inspect4cpp.analyzers.walker import extract_function_signatures

def test_walker_traverses_ast(tmp_path):
    cpp_code = """
    int add(int a, int b) {
        return a + b;
    }

    int main() {
        return add(1, 2);
    }
    """
    cpp_file = tmp_path / "test.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    visited = []

    def visit_fn(cursor, depth):
        visited.append((cursor.kind, cursor.spelling))

    walk(tu.cursor, visit_fn=visit_fn)

    kinds = [kind for kind, name in visited]
    names = [name for kind, name in visited if kind == CursorKind.FUNCTION_DECL]

    assert CursorKind.FUNCTION_DECL in kinds
    assert "add" in names
    assert "main" in names


def test_walker_depth_limit(tmp_path):
    cpp_code = """
    int outer() {
        int inner() { return 0; }
        return inner();
    }
    """
    cpp_file = tmp_path / "depth.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    visited = []

    def visit_fn(cursor, depth):
        visited.append((depth, cursor.kind.name, cursor.spelling))

    walk(tu.cursor, visit_fn=visit_fn, max_depth=1)

    max_depth_visited = max(d for d, _, _ in visited)
    assert max_depth_visited <= 1

def test_extract_function_signatures(tmp_path):
    code = "int add(int a, int b) { return a + b; }"
    cpp_file = tmp_path / "sample.cpp"
    cpp_file.write_text(code)

    tu = parse_cpp_file(str(cpp_file))
    funcs = extract_function_signatures(tu.cursor)

    assert len(funcs) == 1
    assert funcs[0]["name"] == "add"
    assert funcs[0]["args"] == ["a", "b"]