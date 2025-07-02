from clang.cindex import Cursor

def walk(cursor: Cursor, depth=0, visit_fn=None, result=None, max_depth=None):
    """
    Generic AST walker for Clang. Applies visit_fn to each node.
    """
    if max_depth is not None and depth > max_depth:
        return result

    if visit_fn:
        visit_fn(cursor, depth)
    if result is not None:
        result.append(cursor)

    for child in cursor.get_children():
        walk(child, depth + 1, visit_fn=visit_fn, result=result, max_depth=max_depth)

    return result

def collect_nodes_by_kind(cursor, kind):
    """Collects all AST nodes of a given kind from a subtree."""
    matches = []

    def visitor(node, depth):
        if node.kind == kind:
            matches.append(node)

    walk(cursor, visit_fn=visitor)
    return matches

from clang.cindex import CursorKind

def extract_function_signatures(cursor):
    """
    Extracts function declarations: name + argument names
    """
    functions = []

    def visit(node, _):
        if node.kind == CursorKind.FUNCTION_DECL:
            name = node.spelling
            args = [arg.spelling for arg in node.get_arguments()]
            functions.append({
                "name": name,
                "args": args,
                "location": str(node.location)
            })

    walk(cursor, visit_fn=visit)
    return functions