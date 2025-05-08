# src/inspect4cpp/analyzers/ast_parser.py
import os
import platform
import clang.cindex

# Automatically set the libclang path based on the operating system
if platform.system() == "Darwin":  # macOS
    libclang_path = "/opt/homebrew/opt/llvm/lib/libclang.dylib"
elif platform.system() == "Linux":
    libclang_path = "/usr/lib/llvm-14/lib/libclang.so"
else:
    raise RuntimeError("Unsupported operating system for Clang configuration.")

if os.path.exists(libclang_path):
    clang.cindex.Config.set_library_file(libclang_path)
else:
    raise RuntimeError(f"libclang not found at {libclang_path}. Please check your LLVM installation.")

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