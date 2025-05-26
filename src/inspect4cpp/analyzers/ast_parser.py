import os
import platform
import clang.cindex


def get_libclang_path():
    if platform.system() == "Darwin":
        return "/opt/homebrew/opt/llvm/lib/libclang.dylib"
    elif platform.system() == "Linux":
        return "/usr/lib/llvm-14/lib/libclang.so"
    else:
        raise RuntimeError("Unsupported OS for Clang")


libclang_path = get_libclang_path()
if os.path.exists(libclang_path):
    clang.cindex.Config.set_library_file(libclang_path)
else:
    raise RuntimeError(f"libclang not found at {libclang_path}")


def parse_cpp_file(filepath, clang_args=None):
    """
    Parses a C++ file and returns its TranslationUnit (AST root).
    """
    index = clang.cindex.Index.create()
    clang_args = clang_args or ['-std=c++17']

    try:
        tu = index.parse(filepath, args=clang_args)
        return tu
    except clang.cindex.TranslationUnitLoadError as e:
        raise RuntimeError(f"Failed to parse {filepath}. Check compile flags. Error: {e}")


def print_ast(cursor, indent=0):
    """
    Debug tool: prints the AST structure.
    """
    print('  ' * indent + f'{cursor.kind.name}: {cursor.spelling}')
    for child in cursor.get_children():
        print_ast(child, indent + 1)