from clang.cindex import CursorKind
from json2html import json2html
import os
import json
from typing import Optional

def build_call_graph(cursor, file_path: Optional[str] = None):
    """
    Build a function call graph from a given Clang AST cursor.

    Args:
        cursor: The Clang AST root cursor.
        file_path (str, optional): If provided, only include functions from this file.

    Returns:
        dict: A dictionary structured like inspect4py's call graph format.
    """
    call_graph = {
        "functions": {},
        "body": {"local": []}
    }

    def get_location(loc):
        if loc.file:
            return f"{loc.file}:{loc.line}"
        return "unknown"

    def get_full_function_name(node):
        names = []
        current = node
        while current and current.kind != CursorKind.TRANSLATION_UNIT:
            if current.spelling:
                names.append(current.spelling)
            current = current.semantic_parent
        return "::".join(reversed(names))

    def visit(node, current_function=None):
        nonlocal call_graph

        if node.kind in [CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD]:
            if not node.location.file:
                return
            if file_path and str(node.location.file) != file_path:
                return
            current_function = get_full_function_name(node)
            if current_function not in call_graph["functions"]:
                call_graph["functions"][current_function] = {"local": []}

        elif node.kind == CursorKind.CALL_EXPR:
            callee = get_full_function_name(node.referenced) if node.referenced else "<unknown>"
            if current_function:
                call_graph["functions"].setdefault(current_function, {"local": []})["local"].append(callee)
            else:
                call_graph["body"]["local"].append(callee)

        for child in node.get_children():
            visit(child, current_function)

    visit(cursor)
    return call_graph

def call_graph_to_html(call_graph_dict, output_path: Optional[str] = None):
    """
    Convert call graph JSON to HTML and optionally write to a file.

    Args:
        call_graph_dict (dict): The call graph as a dictionary.
        output_path (str, optional): Path to save the HTML file. If None, returns HTML string.

    Returns:
        str: HTML string if output_path is not specified.
    """
    html_content = json2html.convert(json=call_graph_dict)
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
    return html_content