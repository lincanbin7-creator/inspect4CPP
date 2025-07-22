from clang.cindex import CursorKind

def extract_call_graph(cursor):
    """
    Traverse the AST (Abstract Syntax Tree) and extract caller–callee relationships 
    from a C++ source file using libclang.

    This function supports:
    - Free functions
    - Member functions (methods)
    - Constructors and destructors
    - Recursive function calls
    - Fully qualified names using semantic parent traversal

    Args:
        cursor (clang.cindex.Cursor): Root AST cursor, typically from a TranslationUnit.

    Returns:
        Dict[str, List[str]]: A dictionary mapping each fully qualified caller name 
        to a list of fully qualified callee names.

        Example:
            {
                "main": ["foo", "bar"],
                "foo": ["baz"],
                "bar": []
            }
    """
    call_map = {}  # Maps caller -> list of callees
    current_function = None

    def get_qualified_name(node):
        """
        Construct the fully qualified name of a declaration or reference by 
        walking up through semantic parents (e.g., namespace/class scopes).

        Args:
            node (clang.cindex.Cursor): AST node to resolve.

        Returns:
            str: Fully qualified name like 'MyNamespace::MyClass::method'.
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
        """
        Recursively visit AST nodes to detect function definitions and 
        function call expressions.

        For each function, we track its callees and store the mapping.
        """
        nonlocal current_function

        if node.kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD):
            # Entering a new function definition
            prev_function = current_function
            current_function = get_qualified_name(node)

            if current_function and current_function not in call_map:
                call_map[current_function] = []

            for child in node.get_children():
                visit(child)

            current_function = prev_function  # Restore previous scope

        elif node.kind == CursorKind.CALL_EXPR:
            if current_function:
                # Try to resolve the name of the callee
                callee = (
                    get_qualified_name(node.referenced)
                    if node.referenced else "<unknown>"
                )
                call_map.setdefault(current_function, []).append(callee)

            for child in node.get_children():
                visit(child)

        else:
            # Continue walking the AST
            for child in node.get_children():
                visit(child)

    # Start AST traversal
    visit(cursor)
    return call_map