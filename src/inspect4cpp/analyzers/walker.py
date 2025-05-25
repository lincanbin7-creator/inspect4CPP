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