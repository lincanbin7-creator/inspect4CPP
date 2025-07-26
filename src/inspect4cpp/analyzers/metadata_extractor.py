"""
metadata_extractor.py
===================================================================================

This module statically analyzes a C++ source file by traversing the Clang AST and
extracting structured metadata about global functions, classes, structs, global variables,
and enumerations. It is designed for static analysis tools, documentation generation,
or source code indexing engines.

Features
--------
- Extracts declarations for:
    - Global functions (name, parameters, location, docstring)
    - Structs (name, member fields with types, location, docstring)
    - Classes (name, methods and fields with types/access/doc, location)
    - Global variables (name, type, location, docstring)
    - Enums (name, constants with values and location, docstring)
- Captures optional inline documentation (`raw_comment`)
- Reports file location as relative path if `base_dir` is provided

Returned Data Structure
-----------------------
Returns a dictionary with keys:
    {
        "functions": [ ... ],
        "structs": [ ... ],
        "classes": [ ... ],
        "globals": [ ... ],
        "enums": [ ... ]
    }

Each item is a dictionary containing relevant fields like `name`, `location`, `doc`, etc.
"""

import os
import clang.cindex
from clang.cindex import CursorKind
from inspect4cpp.utils.file_utils import collect_cpp_files


def extract_metadata_from_ast(cursor, base_dir=None):
    """
    Extracts structured metadata from a Clang AST root cursor.

    Supported elements:
    - Global functions:
        - name, parameters, location, optional documentation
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
        cursor (clang.cindex.Cursor): AST root cursor from Clang translation unit.
        base_dir (str or None): If provided, file paths will be converted to relative paths.

    Returns:
        dict: A dictionary with keys: functions, structs, classes, globals, enums.
    """
    metadata = {
        "functions": [],
        "structs": [],
        "classes": [],
        "globals": [],
        "enums": [],
    }

    def get_doc(node):
        """
        Helper function to extract documentation comments.

        Args:
            node (clang.cindex.Cursor): AST node with potential documentation.

        Returns:
            str or None: Cleaned documentation string, or None if not found.
        """
        raw = node.raw_comment
        if raw:
            return raw.strip().replace("\r\n", "\n")
        return None

    def relpath(location):
        """
        Converts a Clang source location to a relative path string if possible.

        Args:
            location (clang.cindex.SourceLocation): The source location of a node.

        Returns:
            str: Relative path with line number (e.g., 'src/foo.cpp:12').
        """
        if location.file and base_dir:
            return os.path.relpath(str(location.file), base_dir) + f":{location.line}"
        elif location.file:
            return f"{location.file}:{location.line}"
        return "unknown"

    def visit(node, parent_kind=None):
        """
        Recursively visits AST nodes and collects relevant metadata.

        Args:
            node (clang.cindex.Cursor): Current AST node to inspect.
            parent_kind (clang.cindex.CursorKind or None): The kind of the parent node.
        """
        kind = node.kind
        spelling = node.spelling
        location_str = relpath(node.location)
        doc = get_doc(node)

        # Global function declarations
        if kind == CursorKind.FUNCTION_DECL:
            func = {
                "name": spelling,
                "parameters": [p.spelling for p in node.get_arguments()],
                "location": location_str,
            }
            if doc:
                func["doc"] = doc
            metadata["functions"].append(func)

        # Struct definitions
        elif kind == CursorKind.STRUCT_DECL and spelling:
            struct = {"name": spelling, "members": [], "location": location_str}
            if doc:
                struct["doc"] = doc
            for child in node.get_children():
                if child.kind == CursorKind.FIELD_DECL:
                    field = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "location": relpath(child.location),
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
                "location": location_str,
            }
            if doc:
                cls["doc"] = doc
            for child in node.get_children():
                # Method inside class
                if child.kind == CursorKind.CXX_METHOD:
                    method = {
                        "name": child.spelling,
                        "parameters": [p.spelling for p in child.get_arguments()],
                        "return_type": child.result_type.spelling,
                        "access": str(child.access_specifier),
                        "location": relpath(child.location),
                    }
                    comment = get_doc(child)
                    if comment:
                        method["doc"] = comment
                    cls["methods"].append(method)
                # Field inside class
                elif child.kind == CursorKind.FIELD_DECL:
                    field = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "access": str(child.access_specifier),
                        "location": relpath(child.location),
                    }
                    comment = get_doc(child)
                    if comment:
                        field["doc"] = comment
                    cls["members"].append(field)
            metadata["classes"].append(cls)

        # Global variable declarations
        elif kind == CursorKind.VAR_DECL and parent_kind != CursorKind.CLASS_DECL:
            var = {
                "name": spelling,
                "type": node.type.spelling,
                "location": location_str,
            }
            if doc:
                var["doc"] = doc
            metadata["globals"].append(var)

        # Enum definitions
        elif kind == CursorKind.ENUM_DECL and spelling:
            enum = {"name": spelling, "location": location_str, "constants": []}
            if doc:
                enum["doc"] = doc
            for child in node.get_children():
                if child.kind == CursorKind.ENUM_CONSTANT_DECL:
                    enum["constants"].append(
                        {
                            "name": child.spelling,
                            "value": child.enum_value,
                            "location": relpath(child.location),
                        }
                    )
            metadata["enums"].append(enum)

        # Recursively visit children
        for child in node.get_children():
            visit(child, kind)

    # Begin recursive traversal from root cursor
    visit(cursor)
    return metadata
