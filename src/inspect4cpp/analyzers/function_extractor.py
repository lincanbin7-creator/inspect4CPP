"""
function_extractor.py
==========================================================================

This module statically analyses C/C++ source files using libclang to extract detailed
function-level metadata. It traverses the Clang AST to gather semantic and structural
information about both free functions and class/struct member functions.

Features
--------
- Supports free functions, class methods, constructors, and destructors
- Captures:
    - Function/method names and full qualified names
    - Parameter names and types
    - Return type annotations
    - Access specifiers (public/protected/private)
    - Static and virtual qualifiers
    - Line number range and source code text
    - Function calls, return statements, and call-result variable assignments
    - Nested functions (e.g. lambdas or inline definitions)
    - Raw documentation comments (`///` or `/** */`)

- Respects class/struct nesting for namespacing
- Provides fallback for source location if unavailable

Returned Structure
------------------
Each extracted function is returned in a dictionary of the form:
    {
        "FunctionName" or "ClassName::Method": {
            "args": [str],
            "annotated_arg_types": {name: type},
            "annotated_return_type": str,
            "calls": [str],              # Called function names
            "returns": [str],            # Return expression strings
            "store_vars_calls": {var: func},  # Variables storing function call results
            "source": str,              # Extracted code string (tokens)
            "access": "AccessSpecifier.PUBLIC",  # Optional
            "is_method": bool,
            "is_static": bool,
            "is_virtual": bool,
            ...
        }
    }
"""

from clang.cindex import Cursor, CursorKind, AccessSpecifier, Index
from typing import Dict, Any, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


def extract_functions(
    cursor: Cursor, file_path: Optional[str] = None
) -> Dict[str, Dict[str, Any]]:
    """
    Extract function-level metadata from a Clang AST cursor in a format compatible with inspect4py-style tools.

    This function captures:
    - Function names (including class context if applicable)
    - Parameter names and types
    - Return type
    - Access specifier and modifiers (static, virtual, etc.)
    - Documentation strings
    - Calls within the body (function calls, return values)
    - Variables that store function call results
    - Whether it's a method, constructor, or destructor
    - Source file and line range
    - Nested functions (e.g., lambdas)

    Args:
        cursor (Cursor): Clang AST cursor from the translation unit root or subtree.
        file_path (str, optional): Used as fallback if location is not defined.

    Returns:
        Dict[str, Dict[str, Any]]: Mapping from fully qualified function names to their metadata.
    """
    functions = {}

    def get_doc(node: Cursor) -> Dict[str, str]:
        """Extract documentation in a structured format."""
        raw = node.raw_comment
        return {
            "short_description": "",
            "long_description": "",
            "full": raw.strip().replace("\r\n", "\n") if raw else "",
        }

    def get_source_code(node: Cursor) -> Optional[str]:
        """Attempt to reconstruct the source code tokens of a node."""
        try:
            return " ".join(token.spelling for token in node.get_tokens())
        except Exception as e:
            logger.warning(f"Failed to get source for {node.spelling}: {e}")
            return None

    def format_location(loc) -> Tuple[str, int]:
        """Format location safely."""
        return (loc.file.name, loc.line) if loc.file else (file_path or "unknown", 0)

    def analyze_function_body(
        node: Cursor,
    ) -> Tuple[List[str], List[str], Dict[str, str]]:
        """Extract function calls, returns, and variable-assignments from the body."""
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

            # Recursive descent into deeper child nodes
            sub_calls, sub_returns, sub_stores = analyze_function_body(child)
            calls.extend(sub_calls)
            returns.extend(sub_returns)
            store_vars_calls.update(sub_stores)

        return list(set(calls)), returns, store_vars_calls

    def visit(node: Cursor, class_context: Optional[str] = None):
        kind = node.kind

        if kind in (
            CursorKind.FUNCTION_DECL,
            CursorKind.CXX_METHOD,
            CursorKind.CONSTRUCTOR,
            CursorKind.DESTRUCTOR,
        ):

            file_name, lineno = format_location(node.location)
            params = list(node.get_arguments() or [])
            arg_names = [p.spelling for p in params]
            arg_types = {p.spelling: p.type.spelling for p in params if p.spelling}

            func_name = node.spelling
            full_name = f"{class_context}::{func_name}" if class_context else func_name

            func_info: Dict[str, Any] = {
                "doc": get_doc(node),
                "args": arg_names,
                "annotated_arg_types": arg_types,
                "annotated_return_type": (
                    node.result_type.spelling if node.result_type else None
                ),
                "min_max_lineno": {
                    "min_lineno": node.extent.start.line,
                    "max_lineno": node.extent.end.line,
                },
                "class_name": class_context,
                "is_method": kind
                in (
                    CursorKind.CXX_METHOD,
                    CursorKind.CONSTRUCTOR,
                    CursorKind.DESTRUCTOR,
                ),
                "is_constructor": kind == CursorKind.CONSTRUCTOR,
                "is_destructor": kind == CursorKind.DESTRUCTOR,
                "is_static": getattr(node, "is_static_method", lambda: False)(),
                "is_virtual": getattr(node, "is_virtual_method", lambda: False)(),
                "access": (
                    str(node.access_specifier)
                    if node.access_specifier != AccessSpecifier.INVALID
                    else None
                ),
                "has_body": any(
                    c.kind == CursorKind.COMPOUND_STMT for c in node.get_children()
                ),
                "functions": {},  # Nested functions (e.g., lambdas)
                "calls": [],
                "returns": [],
                "store_vars_calls": {},
                "source": get_source_code(node),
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


def extract_functions_from_file(
    filepath: str, clang_args: List[str] = [], base_dir: str = ""
) -> Dict[str, Dict[str, Any]]:
    """
    Parse a single C++ source file and extract function-level metadata using Clang AST.

    This wrapper initializes the Clang parser, parses the file, and delegates AST traversal
    to the extract_functions() method.

    Args:
        filepath (str): Absolute or relative path to the C++ source file (.cpp, .h, etc.).
        clang_args (List[str]): Optional compilation flags for Clang (e.g., ['-std=c++17', '-Iinclude']).
        base_dir (str): Optional base path used for formatting location paths (currently unused here).

    Returns:
        Dict[str, Dict[str, Any]]: A dictionary mapping function names to their metadata, including:
            - Arguments
            - Return types
            - Documentation
            - Calls and returns
            - Location information
            - Access specifiers
    """
    index = Index.create()

    try:
        tu = index.parse(filepath, args=clang_args)
        return extract_functions(tu.cursor, file_path=filepath)
    except Exception as e:
        print(f"[ERROR] Failed to parse {filepath}: {e}")
        return {}
