import os
from typing import Dict, List, Any
from clang.cindex import Index, CursorKind
from inspect4cpp.utils.file_utils import collect_all_files
# from inspect4cpp.analyzers.ast_parser import get_source_segment  # optional if source not used

def extract_function_body_features(project_path: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Extracts metadata for all non-main function definitions in C/C++ source files within a project.

    This function recursively collects all C/C++ source and header files under the given project path,
    parses them using libclang, and extracts structured information about each top-level function
    definition. The metadata includes name, return type, arguments, and source location (line/column).
    The main() function is explicitly excluded from results.

    Functions defined only in headers or pulled in via #include will be ignored.

    Args:
        project_path (str): Absolute or relative path to the root directory of the C/C++ project.

    Returns:
        Dict[str, List[Dict[str, Any]]]: A dictionary where keys are relative file paths
        (relative to the project root), and values are lists of function metadata. Each function dictionary includes:
            - name (str): Function name.
            - return_type (str): Return type of the function.
            - line (int): Line number where the function is defined.
            - column (int): Column number where the function is defined.
            - parameters (List[Dict[str, str]]): List of parameters with name and type.
    """
    index = Index.create()
    cpp_files = collect_all_files(project_path)
    result: Dict[str, List[Dict[str, Any]]] = {}

    for path in cpp_files:
        try:
            tu = index.parse(path)
            functions = []

            for cursor in tu.cursor.walk_preorder():
                # Skip anything that is not a top-level function declaration
                if cursor.kind == CursorKind.FUNCTION_DECL and cursor.spelling != "main":
                    # Make sure it's defined in the current file (not included via header)
                    if cursor.location.file and cursor.location.file.name != path:
                        continue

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
                        ]
                        # Optional:
                        # "source": get_source_segment(cursor)
                    }
                    functions.append(func_data)

            if functions:
                # Convert path to relative path for clean output
                relpath = os.path.relpath(path, start=project_path)
                result[relpath] = functions

        except Exception as e:
            print(f"[WARN] Failed to parse {path}: {e}")

    return result