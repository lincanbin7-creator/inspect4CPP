# src/inspect4cpp/analyzers/function_extractor.py
import clang.cindex

def extract_functions(translation_unit):
    """
    Extracts function definitions from a C++ translation unit.

    :param translation_unit: A clang.cindex.TranslationUnit object
    :return: A list of dictionaries representing functions
    """
    functions = []

    def visit(node):
        if node.kind == clang.cindex.CursorKind.FUNCTION_DECL:
            func_info = {
                "name": node.spelling,
                "return_type": node.result_type.spelling,
                "parameters": [
                    {
                        "name": arg.spelling,
                        "type": arg.type.spelling
                    } for arg in node.get_arguments()
                ],
                "location": f"{node.location.file}:{node.location.line}"
            }
            functions.append(func_info)

        for child in node.get_children():
            visit(child)

    visit(translation_unit.cursor)
    return functions