import os
import pytest
from inspect4cpp.analyzers.ast_parser import parse_cpp_file
import clang.cindex

def test_valid_cpp_file(tmp_path):
    cpp_code = "int main() { return 0; }"
    cpp_file = tmp_path / "test.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file))
    assert isinstance(tu, clang.cindex.TranslationUnit)
    assert tu.cursor is not None

def test_invalid_file_path():
    with pytest.raises(Exception):
        parse_cpp_file("non_existent_file.cpp")

def test_with_custom_args(tmp_path):
    cpp_code = "#include <iostream>\nint main() { std::cout << 123; return 0; }"
    cpp_file = tmp_path / "test2.cpp"
    cpp_file.write_text(cpp_code)

    tu = parse_cpp_file(str(cpp_file), clang_args=["-std=c++20"])
    assert tu is not None