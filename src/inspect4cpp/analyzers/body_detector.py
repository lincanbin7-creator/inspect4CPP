import os
from typing import Dict, List, Any
from clang.cindex import Index, CursorKind, Config
from inspect4cpp.utils.file_utils import collect_all_files
from inspect4cpp.analyzers.ast_parser import get_source_segment

def extract_function_body_features(project_path: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Extract function features from C/C++ source files, excluding `main` functions.

    Args:
        project_path (str): Path to the root of the C/C++ project.

    Returns:
        dict: A mapping from file path to list of function metadata.
    """
    index = Index.create()
    cpp_files = collect_all_files(project_path)
    result = {}

    for path in cpp_files:
        try:
            tu = index.parse(path)
            functions = []

            for cursor in tu.cursor.walk_preorder():
                if cursor.kind == CursorKind.FUNCTION_DECL and cursor.spelling != "main":
                    if cursor.location.file and cursor.location.file.name != path:
                        continue  # skip included headers

                    func_data = {
                        "name": cursor.spelling,
                        "return_type": cursor.result_type.spelling if cursor.result_type else "",
                        "line": cursor.location.line,
                        "column": cursor.location.column,
                        "parameters": [
                            {
                                "name": arg.spelling,
                                "type": arg.type.spelling
                            }
                            for arg in cursor.get_arguments()
                        ],
                        "source": get_source_segment(path, cursor.extent)
                    }
                    functions.append(func_data)

            if functions:
                result[path] = functions

        except Exception as e:
            print(f"[WARN] Failed to parse {path}: {e}")

    return result