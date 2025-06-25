import os
from clang.cindex import Index, CursorKind
from inspect4cpp.utils.file_utils import collect_all_files

def detect_main_functions(project_path: str) -> dict:
    """
    Detect all `main` function declarations in C/C++ source files.

    Args:
        project_path (str): Path to the root of the C/C++ project.

    Returns:
        dict: A mapping from file path to line/column of `main` functions.
              Example: {
                  "src/main.cpp": [{"line": 10, "column": 5}],
                  "tests/test_main.cpp": [{"line": 42, "column": 3}]
              }
    """
    index = Index.create()
    cpp_files = collect_all_files(project_path)
    result = {}

    for path in cpp_files:
        try:
            tu = index.parse(path)
            mains = []

            for cursor in tu.cursor.get_children():
                if cursor.kind == CursorKind.FUNCTION_DECL and cursor.spelling == "main":
                    location = cursor.location
                    mains.append({"line": location.line, "column": location.column})

            if mains:
                result[path] = mains
        except Exception as e:
            print(f"[WARN] Failed to parse {path}: {e}")

    return result