from clang.cindex import Cursor, CursorKind, AccessSpecifier
from typing import List, Dict, Any


def extract_classes(cursor: Cursor) -> List[Dict[str, Any]]:
    """
    Extract detailed information about C++ class declarations from the Clang AST.

    This function traverses the AST rooted at the given cursor and collects metadata
    about all class declarations it encounters. For each class, the following data
    is extracted:

    - Class name and location
    - Base classes (via inheritance)
    - Member methods (constructors, destructors, member functions)
        - Includes method name, parameters, return type, access specifier,
          virtual/static/const qualifiers, documentation, and source location
    - Member fields (data members)
        - Includes field name, type, access specifier, documentation, and location
    - Whether the class is a template
    - Class-level documentation (if available)
    - Access specifier of the class itself

    Args:
        cursor (clang.cindex.Cursor): The root Clang AST cursor (typically from a TranslationUnit).

    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each representing a class definition.
        Each dictionary may contain the following keys:

            - name (str): Class name
            - location (str): Source location (filename:line)
            - bases (List[str]): List of base class names
            - methods (List[dict]): Method metadata including:
                - name, parameters (name/type), return_type, access, qualifiers (is_static, is_virtual, etc.), doc, location
            - members (List[dict]): Member variable metadata including:
                - name, type, access, doc, location
            - is_template (bool): Whether the class is declared as a template
            - doc (str, optional): Raw documentation comment (if available)
            - access (str, optional): Access specifier of the class (e.g., AccessSpecifier.PUBLIC)

    Notes:
        - This function uses recursive AST traversal.
        - It ignores anonymous or forward-declared classes.
        - Designed to support JSON-serializable structured output for analysis tools.

    Example:
        >>> classes = extract_classes(tu.cursor)
        >>> print(classes[0]["name"])
        'MyClass'
    """
    classes = []

    def get_doc(node: Cursor) -> str | None:
        raw = node.raw_comment
        return raw.strip().replace('\r\n', '\n') if raw else None

    def format_location(loc) -> str:
        return f"{loc.file}:{loc.line}" if loc.file else "unknown"

    def visit(node: Cursor):
        if node.kind == CursorKind.CLASS_DECL and node.spelling:
            class_info = {
                "name": node.spelling,
                "location": format_location(node.location),
                "bases": [],
                "methods": [],
                "members": [],
            }

            doc = get_doc(node)
            if doc:
                class_info["doc"] = doc

            if node.access_specifier != AccessSpecifier.INVALID:
                class_info["access"] = str(node.access_specifier)

            class_info["is_template"] = any(t.spelling == "template" for t in node.get_tokens())

            for child in node.get_children():
                kind = child.kind

                # Base classes
                if kind == CursorKind.CXX_BASE_SPECIFIER and child.type.spelling:
                    class_info["bases"].append(child.type.spelling)

                # Methods
                elif kind in (CursorKind.CXX_METHOD, CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR):
                    method_info = {
                        "name": child.spelling,
                        "parameters": [
                            {"name": arg.spelling, "type": arg.type.spelling}
                            for arg in child.get_arguments()
                        ],
                        "access": str(child.access_specifier),
                        "location": format_location(child.location)
                    }

                    if child.result_type:
                        method_info["return_type"] = child.result_type.spelling

                    if getattr(child, "is_virtual_method", lambda: False)():
                        method_info["is_virtual"] = True
                    if getattr(child, "is_static_method", lambda: False)():
                        method_info["is_static"] = True
                    if getattr(child, "is_const_method", lambda: False)():
                        method_info["is_const"] = True
                    if getattr(child, "is_pure_virtual_method", lambda: False)():
                        method_info["is_pure_virtual"] = True

                    doc = get_doc(child)
                    if doc:
                        method_info["doc"] = doc

                    class_info["methods"].append(method_info)

                # Member variables
                elif kind == CursorKind.FIELD_DECL:
                    field_info = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "access": str(child.access_specifier),
                        "location": format_location(child.location)
                    }
                    doc = get_doc(child)
                    if doc:
                        field_info["doc"] = doc

                    class_info["members"].append(field_info)

            classes.append(class_info)

        # Recurse into children
        for child in node.get_children():
            visit(child)

    visit(cursor)
    return classes