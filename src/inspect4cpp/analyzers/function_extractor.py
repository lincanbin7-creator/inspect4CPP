from clang.cindex import CursorKind, AccessSpecifier
import os

def extract_functions(cursor, file_path=None):
    """
    Extract function-level information from a Clang AST cursor, 
    aligned with inspect4py's JSON output format.

    Args:
        cursor (Cursor): Root or subtree AST cursor from libclang.
        file_path (str): Optional fallback for file location.

    Returns:
        dict: Dictionary of functions, keyed by function name, 
              each containing detailed metadata.
    """
    functions = {}

    def get_doc(node):
        """Extract raw comment/documentation (if any)."""
        raw = node.raw_comment
        return raw.strip().replace('\r\n', '\n') if raw else ""

    def format_location(loc):
        """Extract the line number from location."""
        if loc.file:
            return loc.file.name, loc.line
        return file_path or "unknown", 0

    def analyze_function_body(node):
        """Extract calls, returns, and variable-to-call mappings."""
        calls = []
        returns = []
        store_vars_calls = {}

        for child in node.get_children():
            kind = child.kind

            if kind == CursorKind.CALL_EXPR:
                call_name = child.displayname or child.spelling
                calls.append(call_name)

            elif kind == CursorKind.RETURN_STMT:
                return_expr = " ".join([t.spelling for t in child.get_tokens()])
                returns.append(return_expr)

            elif kind == CursorKind.VAR_DECL:
                for sub in child.get_children():
                    if sub.kind == CursorKind.CALL_EXPR:
                        var_name = child.spelling
                        func_called = sub.displayname or sub.spelling
                        store_vars_calls[var_name] = func_called

            # Recursively analyze inner children
            sub_calls, sub_returns, sub_stores = analyze_function_body(child)
            calls.extend(sub_calls)
            returns.extend(sub_returns)
            store_vars_calls.update(sub_stores)

        return list(set(calls)), returns, store_vars_calls

    def visit(node, class_context=None):
        kind = node.kind

        if kind in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD,
                    CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR):
            file_name, line_no = format_location(node.location)

            # Format parameters
            params = node.get_arguments()
            arg_names = [p.spelling for p in params]
            arg_types = {p.spelling: p.type.spelling for p in params}

            func_name = node.spelling
            full_name = f"{class_context}::{func_name}" if class_context else func_name

            func_info = {
                "doc": {
                    "full": get_doc(node)
                },
                "args": arg_names,
                "annotated_arg_types": arg_types,
                "annotated_return_type": node.result_type.spelling if node.result_type else None,
                "min_max_lineno": {
                    "min_lineno": line_no,
                    "max_lineno": line_no + 1
                },
                "class_name": class_context,
                "is_method": kind in (CursorKind.CXX_METHOD, CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR),
                "is_constructor": kind == CursorKind.CONSTRUCTOR,
                "is_destructor": kind == CursorKind.DESTRUCTOR,
                "is_static": node.is_static_method() if hasattr(node, "is_static_method") else False,
                "is_virtual": node.is_virtual_method() if hasattr(node, "is_virtual_method") else False,
                "access": str(node.access_specifier) if node.access_specifier != AccessSpecifier.INVALID else None,
                "has_body": any(c.kind == CursorKind.COMPOUND_STMT for c in node.get_children()),
                "functions": {},
                "calls": [],
                "returns": [],
                "store_vars_calls": {},
                "source_code": None
            }

            if func_info["has_body"]:
                calls, returns, store_vars_calls = analyze_function_body(node)
                func_info["calls"] = calls
                func_info["returns"] = returns
                func_info["store_vars_calls"] = store_vars_calls

            functions[full_name] = func_info

        elif kind in (CursorKind.CLASS_DECL, CursorKind.STRUCT_DECL) and node.spelling:
            for child in node.get_children():
                visit(child, class_context=node.spelling)

        else:
            for child in node.get_children():
                visit(child, class_context)

    visit(cursor)
    return functions