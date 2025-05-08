# src/inspect4C++/analyzers/ast_parser.py
import clang.cindex

# Adjust this path based on your local libclang installation
clang.cindex.Config.set_library_file("/usr/lib/llvm-14/lib/libclang.so")

def parse_cpp_file(filepath, clang_args=None):
    """
    Parses a C++ source file using libclang and returns a TranslationUnit (AST root).
    :param filepath: Path to the .cpp file to be parsed
    :param clang_args: Optional list of compiler flags (e.g., ['-std=c++17'])
    :return: A clang.cindex.TranslationUnit object representing the AST
    """
    index = clang.cindex.Index.create()

    if clang_args is None:
        clang_args = ['-std=c++17']

    translation_unit = index.parse(filepath, args=clang_args)
    return translation_unit