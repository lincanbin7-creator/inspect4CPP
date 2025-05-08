# tests/test_code_inspection.py
import os
import json
import pytest
from inspect4cpp.core.code_inspection import CodeInspection


def test_code_inspection_basic(tmp_path):
    cpp_code = """
    class TestClass {
    public:
        int getValue() { return 1; }
    };

    int add(int a, int b) {
        return a + b;
    }
    """
    cpp_file = tmp_path / "code.cpp"
    cpp_file.write_text(cpp_code)

    inspector = CodeInspection(str(cpp_file), str(tmp_path))
    result = inspector.run()

    assert "functions" in result
    assert "classes" in result
    assert any(f['name'] == 'add' for f in result['functions'])
    assert any(c['name'] == 'TestClass' for c in result['classes'])


def test_output_file_created(tmp_path):
    cpp_code = "int hello() { return 0; }"
    cpp_file = tmp_path / "hello.cpp"
    cpp_file.write_text(cpp_code)

    inspector = CodeInspection(str(cpp_file), str(tmp_path))
    inspector.run()

    expected_output = tmp_path / "hello_analysis.json"
    assert expected_output.exists()


def test_output_structure(tmp_path):
    cpp_code = "int square(int x) { return x * x; }"
    cpp_file = tmp_path / "square.cpp"
    cpp_file.write_text(cpp_code)

    inspector = CodeInspection(str(cpp_file), str(tmp_path))
    result = inspector.run()

    assert isinstance(result, dict)
    assert "functions" in result and isinstance(result["functions"], list)
    assert "classes" in result and isinstance(result["classes"], list)
    assert "file" in result and result["file"].endswith("square.cpp")


def test_nonexistent_file_raises(tmp_path):
    non_existent = tmp_path / "ghost.cpp"
    with pytest.raises(Exception):
        inspector = CodeInspection(str(non_existent), str(tmp_path))
        inspector.run()