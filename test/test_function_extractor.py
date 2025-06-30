# tests/test_function_extractor.py
import pytest
from inspect4cpp.analyzers.ast_parser import parse_cpp_file
from inspect4cpp.analyzers.function_extractor import extract_functions

def test_single_function(tmp_path):
    cpp_code = """
    int add(int a, int b) {
        return a + b;
    }
    """
    cpp_file = tmp_path / "simple.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    functions = extract_functions(tu)

    assert len(functions) == 1
    assert functions[0]['name'] == 'add'
    assert functions[0]['return_type'] == 'int'
    assert len(functions[0]['parameters']) == 2

def test_no_parameters(tmp_path):
    cpp_code = """
    void greet() {
        // do nothing
    }
    """
    cpp_file = tmp_path / "no_params.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    functions = extract_functions(tu)

    assert len(functions) == 1
    assert functions[0]['name'] == 'greet'
    assert functions[0]['return_type'] == 'void'
    assert functions[0]['parameters'] == []

def test_multiple_functions(tmp_path):
    cpp_code = """
    void foo() {}
    int bar(int x) { return x * 2; }
    """
    cpp_file = tmp_path / "multi.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    functions = extract_functions(tu)

    assert len(functions) == 2
    names = {f['name'] for f in functions}
    assert 'foo' in names
    assert 'bar' in names