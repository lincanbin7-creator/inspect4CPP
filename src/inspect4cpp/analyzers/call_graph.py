from clang.cindex import CursorKind

def build_call_graph(cursor, file_path=None):
    """
    Build a function call graph from a given Clang AST cursor.

    Args:
        cursor: The Clang AST root cursor.
        file_path (str, optional): If provided, only include functions defined in this file.

    Returns:
        List[dict]: A list of call relationships with caller, callee, and call site location.
    """
    call_graph = []

    def get_location(loc):
        """Return a string representation of a source location."""
        if loc and loc.file:
            return f"{loc.file}:{loc.line}"
        return "unknown"

    def get_full_function_name(node):
        """
        Recursively construct the fully qualified name of a function/method,
        including namespaces and classes.
        """
        names = []
        current = node
        while current and current.kind != CursorKind.TRANSLATION_UNIT:
            if current.spelling:
                names.append(current.spelling)
            current = current.semantic_parent
        return "::".join(reversed(names))

    def visit(node, current_function=None):
        """
        Recursively traverse the AST to identify function declarations and call expressions.
        """
        # Skip nodes not belonging to the target file (if provided)
        if node.location and node.location.file:
            if file_path and str(node.location.file) != file_path:
                return

        if node.kind in {CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD,
                         CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR}:
            current_function = get_full_function_name(node)

        elif node.kind == CursorKind.CALL_EXPR:
            # Attempt to resolve the callee name; fallback to <unknown> if not available
            callee = get_full_function_name(node.referenced) if node.referenced else "<unknown>"
            call_graph.append({
                "caller": current_function or "<unknown>",
                "callee": callee,
                "location": get_location(node.location)
            })

        # Traverse children
        for child in node.get_children():
            visit(child, current_function)

    visit(cursor)
    return call_graph