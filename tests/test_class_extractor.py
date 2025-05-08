# tests/test_class_extractor.py
import pytest
from inspect4cpp.analyzers.ast_parser import parse_cpp_file
from inspect4cpp.analyzers.class_extractor import extract_classes

def test_single_class_with_method(tmp_path):
    cpp_code = """
    class MyClass {
    public:
        int getValue() { return 42; }
    };
    """
    cpp_file = tmp_path / "single_class.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    classes = extract_classes(tu)

    assert len(classes) == 1
    assert classes[0]['name'] == 'MyClass'
    assert len(classes[0]['methods']) == 1
    assert classes[0]['methods'][0]['name'] == 'getValue'

def test_class_with_inheritance(tmp_path):
    cpp_code = """
    class Base {};
    class Derived : public Base {
    public:
        void run() {}
    };
    """
    cpp_file = tmp_path / "inheritance.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    classes = extract_classes(tu)

    derived = next(c for c in classes if c['name'] == 'Derived')
    assert 'Base' in derived['bases']
    assert any(m['name'] == 'run' for m in derived['methods'])

def test_multiple_classes(tmp_path):
    cpp_code = """
    class A { void a() {} };
    class B { int b(int x) { return x; } };
    """
    cpp_file = tmp_path / "multi_classes.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    classes = extract_classes(tu)

    names = {cls['name'] for cls in classes}
    assert 'A' in names
    assert 'B' in names
    assert any(m['name'] == 'b' for cls in classes for m in cls['methods'])