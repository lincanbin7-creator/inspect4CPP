# src/inspect4cpp/analyzers/class_extractor.py
import clang.cindex

def extract_classes(translation_unit):
    """
    Extracts class definitions from a C++ translation unit.

    :param translation_unit: A clang.cindex.TranslationUnit object
    :return: A list of dictionaries representing classes
    """
    classes = []

    def visit(node):
        if node.kind == clang.cindex.CursorKind.CLASS_DECL and node.is_definition():
            class_info = {
                "name": node.spelling,
                "bases": [base.spelling for base in node.get_children()
                          if base.kind == clang.cindex.CursorKind.CXX_BASE_SPECIFIER],
                "methods": [],
                "location": f"{node.location.file}:{node.location.line}"
            }
            for child in node.get_children():
                if child.kind == clang.cindex.CursorKind.CXX_METHOD:
                    method_info = {
                        "name": child.spelling,
                        "return_type": child.result_type.spelling,
                        "parameters": [
                            {
                                "name": arg.spelling,
                                "type": arg.type.spelling
                            } for arg in child.get_arguments()
                        ],
                        "location": f"{child.location.file}:{child.location.line}"
                    }
                    class_info["methods"].append(method_info)

            classes.append(class_info)

        for child in node.get_children():
            visit(child)

    visit(translation_unit.cursor)
    return classes