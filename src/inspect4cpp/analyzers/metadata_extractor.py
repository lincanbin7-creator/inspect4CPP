'''
Module: metadata_extractor.py

This module provides functionality to extract structured metadata from a Clang AST
cursor for C++ source files. Supported metadata includes functions, structs, classes,
global variables, and enums, along with optional documentation comments and raw source
code segments.
'''

import clang.cindex
from clang.cindex import Cursor, CursorKind
from inspect4cpp.analyzers.ast_parser import get_source_segment

def extract_metadata_from_ast(cursor):
    """
    Extracts structured metadata from a Clang AST root cursor.

    Supported elements:
    - Global functions:
        - name, parameters, location, optional documentation, source
    - Structs:
        - name, member fields (name, type, location, optional documentation), location, optional documentation
    - Classes:
        - name, methods (name, parameters, return type, access, location, optional documentation),
          member fields (name, type, access, location, optional documentation), location, optional documentation
    - Global variables:
        - name, type, location, optional documentation
    - Enums:
        - name, enumerators (name, value, location), location, optional documentation

    Args:
        cursor (clang.cindex.Cursor): AST node to extract metadata from.

    Returns:
        dict: A dictionary with keys: functions, structs, classes, globals, enums.
    """
    metadata = {
        "functions": [],
        "structs": [],
        "classes": [],
        "globals": [],
        "enums": []
    }

    def get_doc(node):
        """
        Helper to extract raw comment string from a node (if any).

        Args:
            node (clang.cindex.Cursor): AST node potentially containing raw_comment.

        Returns:
            str or None: The stripped documentation comment, or None if not present.
        """
        raw = node.raw_comment
        if raw:
            return raw.strip().replace('\r\n','\n')
        return None

    def visit(node, parent_kind=None):
        """
        Recursively visit AST nodes and collect relevant metadata.

        Args:
            node (clang.cindex.Cursor): AST node to inspect.
            parent_kind (clang.cindex.CursorKind or None): The kind of the parent node.
        """
        kind = node.kind
        spelling = node.spelling
        location = node.location
        location_str = f"{location.file}:{location.line}" if location.file else "unknown"
        doc = get_doc(node)

        # Function declarations
        if kind == CursorKind.FUNCTION_DECL:
            func = {
                "name": spelling,
                "parameters": [p.spelling for p in node.get_arguments()],
                "location": location_str,
                "source": get_source_segment(node)
            }
            if doc:
                func["doc"] = doc
            metadata["functions"].append(func)

        # Struct definitions
        elif kind == CursorKind.STRUCT_DECL and spelling:
            struct = {
                "name": spelling,
                "members": [],
                "location": location_str
            }
            if doc:
                struct["doc"] = doc
            for child in node.get_children():
                if child.kind == CursorKind.FIELD_DECL:
                    field = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "location": f"{child.location.file}:{child.location.line}"
                    }
                    comment = get_doc(child)
                    if comment:
                        field["doc"] = comment
                    struct["members"].append(field)
            metadata["structs"].append(struct)

        # Class definitions
        elif kind == CursorKind.CLASS_DECL and spelling:
            cls = {
                "name": spelling,
                "methods": [],
                "members": [],
                "location": location_str
            }
            if doc:
                cls["doc"] = doc
            for child in node.get_children():
                if child.kind == CursorKind.CXX_METHOD:
                    method = {
                        "name": child.spelling,
                        "parameters": [p.spelling for p in child.get_arguments()],
                        "return_type": child.result_type.spelling,
                        "access": str(child.access_specifier),
                        "location": f"{child.location.file}:{child.location.line}",
                        "source": get_source_segment(child)
                    }
                    comment = get_doc(child)
                    if comment:
                        method["doc"] = comment
                    cls["methods"].append(method)
                elif child.kind == CursorKind.FIELD_DECL:
                    field = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "access": str(child.access_specifier),
                        "location": f"{child.location.file}:{child.location.line}"
                    }
                    comment = get_doc(child)
                    if comment:
                        field["doc"] = comment
                    cls["members"].append(field)
            metadata["classes"].append(cls)

        # Global variables (exclude class member fields)
        elif kind == CursorKind.VAR_DECL and parent_kind != CursorKind.CLASS_DECL:
            var = {
                "name": spelling,
                "type": cursor.type.spelling,
                "location": location_str
            }
            if doc:
                var["doc"] = doc
            metadata["globals"].append(var)

        # Enum definitions
        elif kind == CursorKind.ENUM_DECL and spelling:
            enum = {
                "name": spelling,
                "location": location_str,
                "constants": []
            }
            if doc:
                enum["doc"] = doc
            for child in node.get_children():
                if child.kind == CursorKind.ENUM_CONSTANT_DECL:
                    enum["constants"].append({
                        "name": child.spelling,
                        "value": child.enum_value,
                        "location": f"{child.location.file}:{child.location.line}"
                    })
            metadata["enums"].append(enum)

        # Recurse into children
        for child in node.get_children():
            visit(child, kind)

    # Start recursive AST traversal
    visit(cursor)
    return metadata