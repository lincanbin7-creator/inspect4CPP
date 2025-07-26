"""
class_extractor.py
=================================================================

This module statically analyses C++ source code by traversing the Clang AST and extracts
detailed metadata for class-like constructs. It supports regular classes, structs,
and class templates, and collects structural and semantic information about inheritance,
member functions, and fields.

Features
--------
- Detects and extracts:
  - Class/struct/template names and locations
  - Inheritance relationships (base classes)
  - Member functions with parameters, access specifiers, return types, and qualifiers
  - Data members (fields) with type and location
  - Documentation comments attached to classes, methods, and members
- Supports recursive traversal of nested classes
- Optionally formats file locations relative to a given project root

Returned Format
---------------
A list of dictionaries, one per class, with the following structure:
    - name (str): Class or struct name
    - location (str): File path and line number
    - is_template (bool): True if it's a class template
    - bases (List[str]): Names of base classes
    - methods (List[dict]): Member function info (name, args, type, access, etc.)
    - members (List[dict]): Data members with type, name, and access
    - doc (str, optional): Attached comment for the class or member
    - access (str, optional): Access specifier (if class is nested)
"""

import os
from clang.cindex import Cursor, CursorKind, AccessSpecifier
from typing import List, Dict, Any


def extract_classes(cursor: Cursor, base_dir: str = "") -> List[Dict[str, Any]]:
    """
    Recursively traverse the Clang AST to extract metadata from all class-like declarations
    (classes, structs, class templates) found in the given C++ source file.

    This function builds structured information for each class, capturing:
    - Name, source location (with relative paths if `base_dir` provided)
    - Template status, documentation comments, and access specifier
    - Base classes, member functions, and data members with rich attributes

    Args:
        cursor (clang.cindex.Cursor): The root AST node (typically TranslationUnit.cursor)
        base_dir (str): Optional base path to strip from absolute file paths for location reporting

    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each describing a class/struct/template definition.
    """
    classes: List[Dict[str, Any]] = []

    def get_raw_comment(node: Cursor) -> str | None:
        """
        Return the raw documentation comment associated with a node, if any.
        Strips whitespace and normalizes line endings.

        Args:
            node (Cursor): The AST node to inspect

        Returns:
            str | None: The raw comment string or None if not present
        """
        raw = node.raw_comment
        if raw:
            return raw.strip().replace("\r\n", "\n")
        return None

    def format_loc(loc, base_dir: str = "") -> str:
        """
        Format a Clang SourceLocation into a 'relative_path:line' or 'filename:line' string.

        Args:
            loc: The Clang SourceLocation object
            base_dir (str): Base directory to calculate relative path from (optional)

        Returns:
            str: A human-readable file location string
        """
        if loc.file:
            abs_path = str(loc.file)
            if base_dir:
                try:
                    rel_path = os.path.relpath(abs_path, start=base_dir)
                except ValueError:
                    rel_path = abs_path
            else:
                rel_path = os.path.basename(abs_path)
            return f"{rel_path}:{loc.line}"
        return "unknown"

    SUPPORTED_CLASS_KINDS = {
        CursorKind.CLASS_DECL,
        CursorKind.STRUCT_DECL,
        CursorKind.CLASS_TEMPLATE,
    }

    def visit(node: Cursor):
        """
        Recursively visit AST nodes and collect information for each supported class declaration.
        """
        if node.kind not in SUPPORTED_CLASS_KINDS or not node.spelling:
            for c in node.get_children():
                visit(c)
            return

        class_info: Dict[str, Any] = {
            "name": node.spelling,
            "location": format_loc(node.location, base_dir),
            "is_template": (node.kind == CursorKind.CLASS_TEMPLATE),
            "bases": [],
            "methods": [],
            "members": [],
        }

        # Attach class-level documentation
        cdoc = get_raw_comment(node)
        if cdoc:
            class_info["doc"] = cdoc

        # Include access specifier if this is a nested class
        if node.access_specifier != AccessSpecifier.INVALID:
            class_info["access"] = str(node.access_specifier)

        # Process direct children: base specifiers, methods, fields
        for child in node.get_children():
            kind = child.kind

            # Inheritance (base class)
            if kind == CursorKind.CXX_BASE_SPECIFIER:
                base_name = child.type.spelling
                if base_name:
                    class_info["bases"].append(base_name)

            # Member function or constructor/destructor
            elif kind in (
                CursorKind.CXX_METHOD,
                CursorKind.CONSTRUCTOR,
                CursorKind.DESTRUCTOR,
            ):
                method: Dict[str, Any] = {
                    "name": child.spelling,
                    "parameters": [
                        {"name": arg.spelling, "type": arg.type.spelling}
                        for arg in child.get_arguments()
                    ],
                    "access": str(child.access_specifier),
                    "location": format_loc(child.location, base_dir),
                }

                # Optional return type (constructors don’t have one)
                if child.result_type:
                    method["return_type"] = child.result_type.spelling

                # Attach qualifiers
                if getattr(child, "is_virtual_method", lambda: False)():
                    method["is_virtual"] = True
                if getattr(child, "is_static_method", lambda: False)():
                    method["is_static"] = True
                if getattr(child, "is_const_method", lambda: False)():
                    method["is_const"] = True
                if getattr(child, "is_pure_virtual_method", lambda: False)():
                    method["is_pure_virtual"] = True

                # Attach documentation
                mdoc = get_raw_comment(child)
                if mdoc:
                    method["doc"] = mdoc

                class_info["methods"].append(method)

            # Data members (fields)
            elif kind == CursorKind.FIELD_DECL:
                field: Dict[str, Any] = {
                    "name": child.spelling,
                    "type": child.type.spelling,
                    "access": str(child.access_specifier),
                    "location": format_loc(child.location, base_dir),
                }
                fdoc = get_raw_comment(child)
                if fdoc:
                    field["doc"] = fdoc

                class_info["members"].append(field)

        # Append this class to results
        classes.append(class_info)

        # Recurse into nested classes
        for c in node.get_children():
            visit(c)

    visit(cursor)
    return classes
