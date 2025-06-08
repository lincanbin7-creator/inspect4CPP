import os
import platform
import clang.cindex
import ctypes.util

def get_libclang_path():
    """
    Returns the path to the libclang shared library.

    This function first checks the 'LIBCLANG_PATH' environment variable. If it is set and the path exists,
    it returns that path. Otherwise, it falls back to guessing common installation paths based on the OS.
    
    Returns:
        str: Path to the libclang shared library.
    
    Raises:
        RuntimeError: If no valid path can be found.
    """
    env_path = os.getenv("LIBCLANG_PATH")
    if env_path:
        if os.path.exists(env_path):
            print(f"[INFO] Using libclang from environment: {env_path}")
            # Use the path set in environment variable
            return env_path
        else:
            print(f"[WARNING] LIBCLANG_PATH is set but path does not exist: {env_path}")

    # Fallback to automatic detection
    return guess_libclang_path()

def guess_libclang_path():
    """
    Attempts to locate the libclang shared library by checking common installation paths
    based on the current operating system.

    Returns:
        str: Path to the libclang shared library if found.

    Raises:
        RuntimeError: If no valid path is found.
    """
    # Try using system-provided lookup
    libname = ctypes.util.find_library('clang')
    if libname and os.path.exists(libname):
        print(f"[INFO] Found libclang via system lookup: {libname}")
        return libname

    # Guess based on the OS
    system = platform.system()
    common_paths = []

    if system == "Darwin":  # macOS
        common_paths = [
            "/opt/homebrew/opt/llvm/lib/libclang.dylib",
            "/usr/local/opt/llvm/lib/libclang.dylib"
        ]
    elif system == "Linux":
        common_paths = [
            "/usr/lib/llvm-14/lib/libclang.so",
            "/usr/lib/llvm-15/lib/libclang.so",
            "/usr/lib/llvm-16/lib/libclang.so",
            "/usr/lib/x86_64-linux-gnu/libclang-14.so.1"
        ]
    elif system == "Windows":
        common_paths = [
            "C:/Program Files/LLVM/bin/libclang.dll",
            "C:/LLVM/bin/libclang.dll"
        ]
    else:
        raise RuntimeError(f"Unsupported operating system: {system}")

    for path in common_paths:
        if os.path.exists(path):
            print(f"[INFO] Found libclang at: {path}")
            return path

    raise RuntimeError("libclang not found. Please install LLVM or set the LIBCLANG_PATH environment variable.")

libclang_path = get_libclang_path()
clang.cindex.Config.set_library_file(libclang_path)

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