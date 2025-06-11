from clang.cindex import CursorKind, AccessSpecifier

def extract_functions(cursor, file_path=None):
    """
    Extract function-level metadata from a Clang AST cursor and output it in a format
    compatible with inspect4py's JSON structure for HTML rendering.

    Args:
        cursor (Cursor): Root or subtree AST cursor from libclang.
        file_path (str): Optional fallback path.

    Returns:
        dict: JSON-style dictionary containing function-level data.
    """
    functions = {}

    def get_doc(node):
        """Return docstring in inspect4py format."""
        raw = node.raw_comment
        return {
            "short_description": "",
            "long_description": "",
            "full": raw.strip().replace('\r\n', '\n') if raw else ""
        }

    def get_source_code(node):
        try:
            return " ".join([t.spelling for t in node.get_tokens()])
        except:
            return None

    def format_location(loc):
        if loc.file:
            return loc.file.name, loc.line
        return file_path or "unknown", 0

    def analyze_function_body(node):
        calls = []
        returns = []
        store_vars_calls = {}

        for child in node.get_children():
            kind = child.kind

            if kind == CursorKind.CALL_EXPR:
                call_name = child.displayname or child.spelling
                if call_name:
                    calls.append(call_name)

            elif kind == CursorKind.RETURN_STMT:
                ret_val = " ".join(t.spelling for t in child.get_tokens())
                if ret_val:
                    returns.append(ret_val)

            elif kind == CursorKind.VAR_DECL:
                for sub in child.get_children():
                    if sub.kind == CursorKind.CALL_EXPR:
                        var_name = child.spelling
                        func_called = sub.displayname or sub.spelling
                        if var_name and func_called:
                            store_vars_calls[var_name] = func_called

            # Recursive check
            sub_calls, sub_returns, sub_stores = analyze_function_body(child)
            calls.extend(sub_calls)
            returns.extend(sub_returns)
            store_vars_calls.update(sub_stores)

        return list(set(calls)), returns, store_vars_calls

    def visit(node, class_context=None):
        kind = node.kind

        if kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD,
                    CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR):
            file_name, lineno = format_location(node.location)

            # Build argument list
            params = list(node.get_arguments() or [])
            arg_names = [p.spelling for p in params]
            arg_types = {p.spelling: p.type.spelling for p in params if p.spelling}

            func_name = node.spelling
            full_name = f"{class_context}::{func_name}" if class_context else func_name

            func_info = {
                "doc": get_doc(node),
                "args": arg_names,
                "annotated_arg_types": arg_types,
                "annotated_return_type": node.result_type.spelling if node.result_type else None,
                "min_max_lineno": {
                    "min_lineno": lineno,
                    "max_lineno": lineno + 1  # Approximate
                },
                "class_name": class_context,
                "is_method": kind in (CursorKind.CXX_METHOD, CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR),
                "is_constructor": kind == CursorKind.CONSTRUCTOR,
                "is_destructor": kind == CursorKind.DESTRUCTOR,
                "is_static": node.is_static_method() if hasattr(node, "is_static_method") else False,
                "is_virtual": node.is_virtual_method() if hasattr(node, "is_virtual_method") else False,
                "access": str(node.access_specifier) if node.access_specifier != AccessSpecifier.INVALID else None,
                "has_body": any(c.kind == CursorKind.COMPOUND_STMT for c in node.get_children()),
                "functions": {},  # C++ rarely has nested functions, but included for compatibility
                "calls": [],
                "returns": [],
                "store_vars_calls": {},
                "source_code": get_source_code(node)
            }

            if func_info["has_body"]:
                calls, returns, stores = analyze_function_body(node)
                func_info["calls"] = calls
                func_info["returns"] = returns
                func_info["store_vars_calls"] = stores

            functions[full_name] = func_info

        elif kind in (CursorKind.CLASS_DECL, CursorKind.STRUCT_DECL) and node.spelling:
            for child in node.get_children():
                visit(child, class_context=node.spelling)

        else:
            for child in node.get_children():
                visit(child, class_context)

    visit(cursor)
    return functions