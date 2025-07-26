"""
call_graph.py – Static Function Call Graph Extractor using libclang
===================================================================

This module provides functionality to traverse the Clang Abstract Syntax Tree (AST)
and extract a static call graph from C/C++ source code.

Features
--------
- Supports free functions, member functions, constructors, and destructors
- Captures recursive calls and multiple calls to the same callee
- Constructs fully qualified names using semantic scope (namespaces, classes)
- Ignores macro expansion, conditional compilation, and template instantiation
- Suitable for static analysis, dependency visualisation, and refactoring tools
"""

from collections import defaultdict
from clang.cindex import CursorKind


def extract_call_graph(cursor):
    """
    Traverse the AST and extract caller–callee relationships from a C++ source file.

    Args:
        cursor (clang.cindex.Cursor): Root AST cursor, typically from a TranslationUnit.

    Returns:
        Dict[str, List[str]]: A dictionary mapping each fully qualified caller name
        to a list of fully qualified callee names (duplicates removed).
    """
    call_map = defaultdict(set)  # caller -> set of callees
    current_function = None

    def get_qualified_name(node):
        """
        Construct the fully qualified name of a declaration or reference.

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
                CursorKind.NAMESPACE,
            ):
                if node.spelling:
                    names.insert(0, node.spelling)
            node = node.semantic_parent
        return "::".join(names)

    def visit(node):
        """
        Recursively traverse the Clang AST starting from the given node.

        - Detects and enters function, method, constructor, and destructor declarations.
        - Records all `CALL_EXPR` nodes as callee references under the current function.
        - Preserves caller context using `current_function` and restores it after recursion.

        Args:
            node (clang.cindex.Cursor): The current AST node to process.
        """
        nonlocal current_function

        if node.kind in (
            CursorKind.FUNCTION_DECL,
            CursorKind.CXX_METHOD,
            CursorKind.CONSTRUCTOR,
            CursorKind.DESTRUCTOR,
        ):
            # Start of a new function definition
            prev_function = current_function
            current_function = get_qualified_name(node)

            if current_function:
                call_map.setdefault(current_function, set())

            for child in node.get_children():
                visit(child)

            current_function = prev_function  # Restore caller context

        elif node.kind == CursorKind.CALL_EXPR:
            # Handle a function call expression
            if current_function:
                callee = (
                    get_qualified_name(node.referenced)
                    if node.referenced
                    else "<unknown>"
                )
                call_map[current_function].add(callee)

            for child in node.get_children():
                visit(child)

        else:
            # Recurse on all other children
            for child in node.get_children():
                visit(child)

    # Begin traversal from the root
    visit(cursor)

    # Convert sets to sorted lists for output consistency
    return {caller: sorted(callees) for caller, callees in call_map.items()}
