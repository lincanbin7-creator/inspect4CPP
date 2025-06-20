from clang.cindex import CursorKind


def extract_call_graph(cursor, file_path=None):
    """
    Extract caller-callee function relationships from AST.

    Parameters:
        cursor (clang.cindex.Cursor): Root of the AST (usually the TranslationUnit).
        file_path (str): Optional fallback file name (unused here but reserved).

    Returns:
        dict: A mapping of each caller to a list of callees.
              Example: { "main": ["init", "run"], "run": ["step"] }
    """
    call_map = {}
    current_function = None

    def visit(node):
        nonlocal current_function

        kind = node.kind

        # Detect function or method definitions
        if kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD):
            previous_function = current_function
            current_function = node.spelling

            # Ensure entry for this caller
            if current_function and current_function not in call_map:
                call_map[current_function] = []

            # Recurse into children
            for child in node.get_children():
                visit(child)

            current_function = previous_function

        # Detect function calls
        elif kind == CursorKind.CALL_EXPR:
            callee = node.displayname or "<unknown>"
            if current_function:
                call_map.setdefault(current_function, []).append(callee)

            # Recurse into arguments or inner expressions
            for child in node.get_children():
                visit(child)

        # Default recursion
        else:
            for child in node.get_children():
                visit(child)

    visit(cursor)

    return call_map