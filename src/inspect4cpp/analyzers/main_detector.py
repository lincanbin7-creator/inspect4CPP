import os
from clang.cindex import Index, CursorKind
from inspect4cpp.utils.file_utils import collect_all_files

def detect_main_functions(project_path: str) -> dict:
    """
    Detect all `main` function declarations in C/C++ source files, including basic features.

    Args:
        project_path (str): Path to the root of the C/C++ project.

    Returns:
        dict: A mapping from file path to list of detected `main` functions with features.
              Example:
              {
                  "src/main.cpp": [
                      {
                          "line": 10,
                          "column": 5,
                          "feature": {
                              "called_functions": ["init", "run"],
                              "variables_used": ["argc", "argv"],
                              "has_return": True
                          }
                      }
                  ]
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
                    feature = extract_main_features(cursor)
                    mains.append({
                        "line": location.line,
                        "column": location.column,
                        "feature": feature
                    })

            if mains:
                relpath = os.path.relpath(path, start=project_path)
                result[relpath] = mains
        except Exception as e:
            print(f"[WARN] Failed to parse {path}: {e}")

    return result


def extract_main_features(main_cursor):
    """
    Extract features from the main function body.

    Args:
        main_cursor (Cursor): Cursor pointing to the main function.

    Returns:
        dict: Features including called functions, used variables, and return presence.
    """
    features = {
        "called_functions": [],
        "variables_used": [],
        "has_return": False
    }

    def visit(node):
        kind = node.kind

        if kind == CursorKind.CALL_EXPR:
            if node.spelling:
                features["called_functions"].append(node.spelling)

        elif kind == CursorKind.DECL_REF_EXPR:
            if node.spelling:
                features["variables_used"].append(node.spelling)

        elif kind == CursorKind.RETURN_STMT:
            features["has_return"] = True

        for child in node.get_children():
            visit(child)

    visit(main_cursor)
    # Remove duplicates
    features["called_functions"] = sorted(set(features["called_functions"]))
    features["variables_used"] = sorted(set(features["variables_used"]))
    return features