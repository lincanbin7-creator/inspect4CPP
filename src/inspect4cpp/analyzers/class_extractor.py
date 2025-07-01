from clang.cindex import Cursor, CursorKind, AccessSpecifier
from typing import List, Dict, Any

def extract_classes(cursor: Cursor) -> List[Dict[str, Any]]:
    """
    Recursively traverse a Clang AST to collect detailed information on all
    class, struct, and template-class declarations.

    For each discovered class-like entity, this function extracts:
      - 'name'         : the class or struct name
      - 'location'     : source location in "file:line" format
      - 'is_template'  : True if this is a class template
      - 'bases'        : list of base-class type names
      - 'access'       : the access specifier of the class itself (if nested)
      - 'doc'          : raw Doxygen or other comment attached to the declaration
      - 'methods'      : a list of method dictionaries, each containing:
            - name, parameters (name+type), return_type (if any)
            - access specifier, is_static, is_virtual, is_const, is_pure_virtual
            - doc, location
      - 'members'      : a list of field dictionaries, each containing:
            - name, type, access specifier, doc, location

    Args:
        cursor (clang.cindex.Cursor):
            Root of the AST (usually TranslationUnit.cursor).

    Returns:
        List[Dict[str,Any]]:
            One dict per class/struct/template found.
    """
    classes: List[Dict[str, Any]] = []

    def get_raw_comment(node: Cursor) -> str | None:
        """Return the raw comment (Doxygen, etc.) stripped and normalized."""
        raw = node.raw_comment
        if raw:
            # Normalize Windows CRLF to LF
            return raw.strip().replace('\r\n', '\n')
        return None

    def format_loc(loc) -> str:
        """Format a SourceLocation as 'filename:line'."""
        return f"{loc.file}:{loc.line}" if loc.file else "unknown"

    # We treat CLASS_DECL, STRUCT_DECL, and CLASS_TEMPLATE uniformly.
    SUPPORTED_CLASS_KINDS = {
        CursorKind.CLASS_DECL,
        CursorKind.STRUCT_DECL,
        CursorKind.CLASS_TEMPLATE,
    }

    def visit(node: Cursor):
        # Skip any node that isn’t a class/struct/template declaration
        if node.kind not in SUPPORTED_CLASS_KINDS or not node.spelling:
            for c in node.get_children():
                visit(c)
            return

        # We have a class-like node
        class_info: Dict[str, Any] = {
            "name": node.spelling,
            "location": format_loc(node.location),
            "is_template": (node.kind == CursorKind.CLASS_TEMPLATE),
            "bases": [],
            "methods": [],
            "members": [],
        }

        # Attach class-level comment if present
        cdoc = get_raw_comment(node)
        if cdoc:
            class_info["doc"] = cdoc

        # If nested, record its own access specifier
        if node.access_specifier != AccessSpecifier.INVALID:
            class_info["access"] = str(node.access_specifier)

        # Iterate direct children for bases, methods, and fields
        for child in node.get_children():
            kind = child.kind

            # Inheritance list
            if kind == CursorKind.CXX_BASE_SPECIFIER:
                base_name = child.type.spelling
                if base_name:
                    class_info["bases"].append(base_name)

            # Member functions, constructors, destructors
            elif kind in (
                CursorKind.CXX_METHOD,
                CursorKind.CONSTRUCTOR,
                CursorKind.DESTRUCTOR
            ):
                method: Dict[str, Any] = {
                    "name": child.spelling,
                    "parameters": [
                        {"name": arg.spelling, "type": arg.type.spelling}
                        for arg in child.get_arguments()
                    ],
                    "access": str(child.access_specifier),
                    "location": format_loc(child.location),
                }
                # Capture return type when available
                if child.result_type:
                    method["return_type"] = child.result_type.spelling

                # Qualifiers
                if getattr(child, "is_virtual_method", lambda: False)():
                    method["is_virtual"] = True
                if getattr(child, "is_static_method", lambda: False)():
                    method["is_static"] = True
                if getattr(child, "is_const_method", lambda: False)():
                    method["is_const"] = True
                if getattr(child, "is_pure_virtual_method", lambda: False)():
                    method["is_pure_virtual"] = True

                # Attach comment if present
                mdoc = get_raw_comment(child)
                if mdoc:
                    method["doc"] = mdoc

                class_info["methods"].append(method)

            # Field declarations
            elif kind == CursorKind.FIELD_DECL:
                field: Dict[str, Any] = {
                    "name": child.spelling,
                    "type": child.type.spelling,
                    "access": str(child.access_specifier),
                    "location": format_loc(child.location),
                }
                fdoc = get_raw_comment(child)
                if fdoc:
                    field["doc"] = fdoc

                class_info["members"].append(field)

        # Append the collected info
        classes.append(class_info)

        # Recurse into children for nested classes
        for c in node.get_children():
            visit(c)

    # Kick off recursion
    visit(cursor)
    return classes