from clang.cindex import CursorKind


def extract_call_graph(cursor):
    """
    Traverse the AST and extract caller-callee relationships in a C++ source file.

    This function handles free functions, member functions, recursive calls,
    and uses semantic parent to build fully qualified names (e.g., ClassName::method).

    Args:
        cursor (clang.cindex.Cursor): Root AST cursor, typically from TranslationUnit.

    Returns:
        dict: Mapping from caller function names to list of called functions.
              Example: { "main": ["foo"], "foo": ["bar"], "bar": [] }
    """
    call_map = {}
    current_function = None

    def get_qualified_name(node):
        """
        Build fully qualified name using semantic parents.
        """
        names = []
        while node and node.kind != CursorKind.TRANSLATION_UNIT:
            if node.kind in (
                CursorKind.FUNCTION_DECL,
                CursorKind.CXX_METHOD,
                CursorKind.CONSTRUCTOR,
                CursorKind.DESTRUCTOR,
                CursorKind.CLASS_DECL,
                CursorKind.STRUCT_DECL,
                CursorKind.NAMESPACE
            ):
                names.insert(0, node.spelling)
            node = node.semantic_parent
        return "::".join(names)

    def visit(node):
        nonlocal current_function

        if node.kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD):
            prev_function = current_function
            current_function = get_qualified_name(node)

            if current_function and current_function not in call_map:
                call_map[current_function] = []

            for child in node.get_children():
                visit(child)

            current_function = prev_function

        elif node.kind == CursorKind.CALL_EXPR:
            if current_function:
                callee = (
                    get_qualified_name(node.referenced)
                    if node.referenced
                    else "<unknown>"
                )
                call_map.setdefault(current_function, []).append(callee)

            for child in node.get_children():
                visit(child)

        else:
            for child in node.get_children():
                visit(child)

    visit(cursor)
    return call_map