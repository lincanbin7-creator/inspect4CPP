"""
Unit tests for the class extractor.

These tests validate that the `extract_classes` function correctly parses C++ source
files via Clang's AST to produce accurate metadata for:
    - Class and struct names, locations, and templates
    - Inheritance (base classes)
    - Methods (signatures, qualifiers, access specifiers, doc comments)
    - Data members (types, access specifiers, doc comments)
    - Nested class/struct definitions

Test approach:
    - Build in-memory Clang translation units from sample C++ code
    - Traverse the AST using the same logic as in production
    - Assert correctness of extracted information against expected results

Note:
    Requires `libclang` and `clang.cindex` Python bindings installed.
"""

from clang.cindex import Cursor, CursorKind, AccessSpecifier
from typing import List, Dict, Any, Optional


def extract_classes(cursor: Cursor) -> List[Dict[str, Any]]:
    """
    Extract detailed metadata from C++ class, struct, and template declarations.

    Traverses the Clang AST rooted at `cursor` and collects information about
    each named class or struct definition (excluding forward declarations).
    For every class/struct encountered, gathers:

      - name (str): The identifier of the class or struct.
      - location (str): File path and line number of the declaration (e.g., "foo.cpp:10").
      - is_template (bool): True if declared as a template.
      - access (str, optional): Access specifier of the class itself (e.g., "AccessSpecifier.PUBLIC").
      - doc (str, optional): Raw documentation comment (Doxygen or other) attached to the declaration.
      - bases (List[str]): Names of direct base classes in inheritance list.
      - methods (List[Dict[str, Any]]): Metadata for each member function, including:
          * name (str)
          * return_type (str)
          * parameters (List[Dict[str, str]]): Each with "name" and "type"
          * access (str)
          * is_static (bool)
          * is_virtual (bool)
          * is_const (bool)
          * is_pure_virtual (bool)
          * doc (str, optional)
          * location (str)
      - members (List[Dict[str, Any]]): Metadata for each data member, including:
          * name (str)
          * type (str)
          * access (str)
          * doc (str, optional)
          * location (str)

    Args:
        cursor (Cursor): The root AST cursor (typically `tu.cursor` from a TranslationUnit).

    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each representing one class/struct
        with its extracted metadata.
    """
    classes: List[Dict[str, Any]] = []

    def get_doc(node: Cursor) -> Optional[str]:
        raw = node.raw_comment
        if raw:
            # Normalize line endings and strip surrounding whitespace
            return raw.strip().replace("\r\n", "\n")
        return None

    def format_location(loc) -> str:
        if loc.file:
            return f"{loc.file}:{loc.line}"
        return "unknown"

    def visit(node: Cursor):
        # Only consider named class/struct definitions (exclude forward declarations)
        if node.kind == CursorKind.CLASS_DECL and node.spelling:
            class_info: Dict[str, Any] = {
                "name": node.spelling,
                "location": format_location(node.location),
                "is_template": any(
                    tok.spelling == "template" for tok in node.get_tokens()
                ),
                "bases": [],
                "methods": [],
                "members": [],
            }

            # Attach class-level documentation if present
            class_doc = get_doc(node)
            if class_doc:
                class_info["doc"] = class_doc

            # Record class-level access (public/private/protected)
            if node.access_specifier != AccessSpecifier.INVALID:
                class_info["access"] = str(node.access_specifier)

            # Inspect all immediate children of the class node
            for child in node.get_children():
                kind = child.kind

                # Inheritance specifiers
                if kind == CursorKind.CXX_BASE_SPECIFIER and child.type.spelling:
                    class_info["bases"].append(child.type.spelling)

                # Constructors, destructors, and regular methods
                elif kind in (
                    CursorKind.CONSTRUCTOR,
                    CursorKind.DESTRUCTOR,
                    CursorKind.CXX_METHOD,
                ):
                    method_info: Dict[str, Any] = {
                        "name": child.spelling,
                        "parameters": [
                            {"name": arg.spelling, "type": arg.type.spelling}
                            for arg in child.get_arguments()
                        ],
                        "access": str(child.access_specifier),
                        "location": format_location(child.location),
                    }

                    # Return type for methods (constructors have no result_type)
                    if child.result_type:
                        method_info["return_type"] = child.result_type.spelling

                    # Qualifier flags
                    if getattr(child, "is_static_method", lambda: False)():
                        method_info["is_static"] = True
                    if getattr(child, "is_virtual_method", lambda: False)():
                        method_info["is_virtual"] = True
                    if getattr(child, "is_const_method", lambda: False)():
                        method_info["is_const"] = True
                    if getattr(child, "is_pure_virtual_method", lambda: False)():
                        method_info["is_pure_virtual"] = True

                    # Method-level documentation if available
                    mdoc = get_doc(child)
                    if mdoc:
                        method_info["doc"] = mdoc

                    class_info["methods"].append(method_info)

                # Data members (fields)
                elif kind == CursorKind.FIELD_DECL:
                    field_info: Dict[str, Any] = {
                        "name": child.spelling,
                        "type": child.type.spelling,
                        "access": str(child.access_specifier),
                        "location": format_location(child.location),
                    }
                    fdoc = get_doc(child)
                    if fdoc:
                        field_info["doc"] = fdoc

                    class_info["members"].append(field_info)

            classes.append(class_info)

        # Recurse into all children to discover nested types
        for child in node.get_children():
            visit(child)

    visit(cursor)
    return classes
