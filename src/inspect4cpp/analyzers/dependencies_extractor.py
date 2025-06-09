from clang.cindex import CursorKind

def extract_dependencies(cursor, file_path=None):
    """
    Extracts various kinds of dependencies from the AST.

    Supported dependency types:
    - Function calls: which functions are invoked by which other functions
    - Class-to-class dependencies: via field types and method parameters
    - Include directives: #include statements
    - Namespace references: std, custom namespaces, etc.

    Args:
        cursor (clang.cindex.Cursor): Root AST node (typically translation unit).
        file_path (str): Optional fallback file name.

    Returns:
        dict: {
            "calls": [...],
            "class_dependencies": [...],
            "includes": [...],
            "namespace_refs": [...]
        }
    """
    calls = []
    class_deps = []
    includes = []
    namespace_refs = []

    current_function = None
    current_class = None

    def format_loc(loc):
        if loc.file:
            return f"{loc.file}:{loc.line}"
        return "unknown"

    def is_builtin_type(type_name):
        return type_name in {
            "int", "float", "double", "char", "bool", "void",
            "size_t", "unsigned", "long", "short",
            "std::string", "std::vector", "std::map"  # can be ignored or filtered
        }

    def visit(node, parent=None):
        nonlocal current_function, current_class

        kind = node.kind

        # Head file includes
        if kind == CursorKind.INCLUSION_DIRECTIVE:
            includes.append({
                "file": node.spelling,
                "location": format_loc(node.location)
            })

        # Namespace usage
        elif kind == CursorKind.NAMESPACE_REF:
            namespace_refs.append({
                "namespace": node.spelling,
                "location": format_loc(node.location)
            })

        # Class/Struct declaration
        elif kind in (CursorKind.CLASS_DECL, CursorKind.STRUCT_DECL) and node.spelling:
            prev_class = current_class
            current_class = node.spelling

            for child in node.get_children():
                # Class field dependencies
                if child.kind == CursorKind.FIELD_DECL:
                    dep_type = child.type.spelling
                    if not is_builtin_type(dep_type):
                        class_deps.append({
                            "class": current_class,
                            "depends_on": dep_type,
                            "context": "member",
                            "location": format_loc(child.location)
                        })

                # Method parameter dependencies
                elif child.kind == CursorKind.CXX_METHOD:
                    for param in child.get_arguments():
                        param_type = param.type.spelling
                        if not is_builtin_type(param_type):
                            class_deps.append({
                                "class": current_class,
                                "depends_on": param_type,
                                "context": "method_param",
                                "location": format_loc(param.location)
                            })

            # Recurse inside the class body
            for child in node.get_children():
                visit(child, node)

            current_class = prev_class

        # Function declaration (global or method)
        elif kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD):
            prev_function = current_function
            current_function = node.spelling
            for child in node.get_children():
                visit(child, node)
            current_function = prev_function

        # Function call expression
        elif kind == CursorKind.CALL_EXPR:
            callee = node.displayname or "<unknown>"
            calls.append({
                "caller": current_function or "<unknown>",
                "callee": callee,
                "location": format_loc(node.location)
            })
            for child in node.get_children():
                visit(child, node)

        else:
            for child in node.get_children():
                visit(child, node)

    visit(cursor)

    return {
        "calls": calls,
        "class_dependencies": class_deps,
        "includes": includes,
        "namespace_refs": namespace_refs
    }