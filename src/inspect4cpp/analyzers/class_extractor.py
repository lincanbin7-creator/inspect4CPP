from clang.cindex import CursorKind, AccessSpecifier

def extract_classes(cursor):
    """
    Extract class declarations and details from the AST cursor.

    Returns:
        List[dict]: List of class metadata dictionaries.
    """
    classes = []

    def get_doc(node):
        raw = node.raw_comment
        return raw.strip().replace('\r\n', '\n') if raw else None

    def format_location(loc):
        if loc.file:
            return f"{loc.file}:{loc.line}"
        return "unknown"

    def visit(node):
        if node.kind == CursorKind.CLASS_DECL and node.spelling:
            cls = {
                "name": node.spelling,
                "location": format_location(node.location),
                "bases": [],
                "methods": [],
                "members": [],
                "doc": get_doc(node),
                "is_template": False,
                "access": str(node.access_specifier) if node.access_specifier != AccessSpecifier.INVALID else None
            }

            # Check if this class is a template
            for token in node.get_tokens():
                if token.spelling == "template":
                    cls["is_template"] = True
                    break

            for child in node.get_children():
                # Base classes
                if child.kind == CursorKind.CXX_BASE_SPECIFIER:
                    cls["bases"].append(child.type.spelling)

                # Methods
                elif child.kind in [CursorKind.CXX_METHOD, CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR]:
                    method = {
                        "name": child.spelling,
                        "parameters": [
                            {
                                "name": arg.spelling,
                                "type": arg.type.spelling
                            } for arg in child.get_arguments()
                        ],
                        "return_type": child.result_type.spelling if child.result_type else None,
                        "is_virtual": child.is_virtual_method() if hasattr(child, "is_virtual_method") else False,
                        "is_static": child.is_static_method() if hasattr(child, "is_static_method") else False,
                        "access": str(child.access_specifier),
                        "location": format_location(child.location),
                        "doc": get_doc(child),
                        "is_const": child.is_const_method() if hasattr(child, "is_const_method") else False,
                        "is_pure_virtual": child.is_pure_virtual_method() if hasattr(child, "is_pure_virtual_method") else False
                    }
                    cls["methods"].append(method)

                # Fields
                elif child.kind == CursorKind.FIELD_DECL:
                    member = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "access": str(child.access_specifier),
                        "location": format_location(child.location),
                        "doc": get_doc(child)
                    }
                    cls["members"].append(member)

            classes.append(cls)

        # Recurse
        for c in node.get_children():
            visit(c)

    visit(cursor)
    return classes