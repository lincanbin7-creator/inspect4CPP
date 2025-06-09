from clang.cindex import CursorKind, AccessSpecifier

def extract_functions(cursor, file_path=None):
    """
    Extract detailed function-level metadata from a Clang AST cursor.

    Supported constructs:
    - Free functions
    - Class/struct member functions
    - Constructors and destructors

    Args:
        cursor (Cursor): Root or subtree AST cursor from libclang.
        file_path (str): Optional fallback for file location.

    Returns:
        List[dict]: A list of dictionaries, each representing a function or method.
    """
    functions = []

    def get_doc(node):
        """Extract raw comment/documentation (if any)."""
        raw = node.raw_comment
        return raw.strip().replace('\r\n', '\n') if raw else None

    def format_location(loc):
        """Format the file and line number as a string."""
        if loc.file:
            return f"{loc.file}:{loc.line}"
        return "unknown"

    def visit(node, class_context=None):
        kind = node.kind

        # Handle functions and methods
        if kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD,
                    CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR):
            location_str = format_location(node.location)

            # Format parameters as list of (name, type)
            params = []
            for p in node.get_arguments():
                param_type = p.type.spelling if p.type else "unknown"
                params.append({
                    "name": p.spelling,
                    "type": param_type
                })

            func_info = {
                "name": node.spelling,
                "parameters": params,
                "return_type": node.result_type.spelling if node.result_type else None,
                "location": location_str,
                "file": str(node.location.file) if node.location.file else file_path,
                "doc": get_doc(node),
                "is_method": kind in (CursorKind.CXX_METHOD, CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR),
                "is_constructor": kind == CursorKind.CONSTRUCTOR,
                "is_destructor": kind == CursorKind.DESTRUCTOR,
                "is_static": node.is_static_method() if hasattr(node, "is_static_method") else False,
                "is_virtual": node.is_virtual_method() if hasattr(node, "is_virtual_method") else False,
                "class_name": class_context,
                "access": str(node.access_specifier) if node.access_specifier != AccessSpecifier.INVALID else None,
                "is_definition": node.is_definition(),
                "has_body": any(c.kind == CursorKind.COMPOUND_STMT for c in node.get_children())
            }

            functions.append(func_info)

        # If class or struct, recurse with context
        elif kind in (CursorKind.CLASS_DECL, CursorKind.STRUCT_DECL) and node.spelling:
            for child in node.get_children():
                visit(child, class_context=node.spelling)
        else:
            for child in node.get_children():
                visit(child, class_context)

    visit(cursor)
    return functions