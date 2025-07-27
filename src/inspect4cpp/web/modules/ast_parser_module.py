"""
ast_parser_module.py

This module defines the Streamlit interface for the AST Parser component of inspect4C++.

It enables users to:
- Upload individual C++ source files (.cpp, .h) or a .zip archive
- Optionally provide Clang compilation flags (e.g. -std=c++17)
- Filter displayed AST nodes by kind (e.g. function, class)
- Set a maximum depth for tree traversal (0 = unlimited)
- Visualise and download AST trees for one or multiple files

AST parsing is performed using Clang and inspect4cpp.analyzers.ast_parser,
with the tree formatted and rendered for each source file.
"""

import os
import json
import tempfile
import streamlit as st
from inspect4cpp.analyzers.ast_parser import parse_cpp_file, print_ast
from inspect4cpp.utils.file_utils import collect_cpp_files

# Mapping from simplified UI keywords to Clang AST node kinds
KIND_MAP = {
    "function": "FUNCTION_DECL",
    "class": "CLASS_DECL",
    "struct": "STRUCT_DECL",
    "var": "VAR_DECL",
    "enum": "ENUM_DECL",
}


def render_ast_parser_module():
    """
    Render the AST Parser interface in Streamlit.

    Provides an interactive form for uploading C++ files and viewing their
    corresponding abstract syntax tree (AST) structures.

    UI Features:
    - File uploader for .cpp or .zip files
    - Text input for optional Clang arguments
    - AST node kind filter
    - Maximum depth slider (0 = unlimited)
    - Subtree rendering and download buttons
    """
    st.markdown(
        "<h2 style='text-align: center;'>AST Parser</h2>", unsafe_allow_html=True
    )

    # Expandable instructions section
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Explore the AST (Abstract Syntax Tree) generated from C++ source code using inspect4C++.
        - Upload a `.cpp` file or a `.zip` archive containing multiple source/header files.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`
        3. Choose the maximum AST depth and the kinds of nodes you want to filter (e.g. function, class)
        4. Click "Start Analysis"
        5. View the AST tree or download it as a text file

        **Notes:**
        - Header paths can be added via `-I` flags (e.g. `-Iinclude`).
        - Tree depth 0 means "unlimited".

        **Example Clang Flags:**
        ```
        -std=c++17 -Iinclude -Isrc/common
        ```
        """
        )

    # File upload UI
    uploaded_file = st.file_uploader(
        "Upload a .cpp file or a .zip archive", type=["cpp", "zip"]
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # AST display options
    max_depth = st.slider("Maximum AST depth (0 = unlimited)", 0, 20, 0)
    filter_kinds = st.multiselect(
        "Filter AST node kinds", options=list(KIND_MAP.keys()), default=[]
    )

    # Execute button
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file to temporary directory
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle zip or individual .cpp/.h file
            if input_path.endswith(".zip"):
                import zipfile

                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)

                try:
                    filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
                except ValueError:
                    st.error("No .cpp or .h files found in the archive.")
                    return

                if not filepaths:
                    st.error("No .cpp or .h files found after extraction.")
                    return
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error("Only .cpp or .h files are supported.")
                    return
                filepaths = [input_path]

            # Split flags for Clang parser
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            # Resolve Clang cursor kinds if user selected filters
            filter_kinds_set = (
                {
                    getattr(__import__("clang.cindex").cindex.CursorKind, KIND_MAP[k])
                    for k in filter_kinds
                }
                if filter_kinds
                else None
            )

            st.info(f"Detected {len(filepaths)} file(s) for analysis.")

            # Parse and render AST per file
            for idx, file in enumerate(filepaths):
                res = parse_cpp_file(
                    filepath=file,
                    clang_args=clang_args,
                    check_only=False,
                    verbose=True,
                    show_ast=False,
                )

                display_name = os.path.basename(file)
                if res.get("tu"):  # Translation unit exists
                    st.subheader(f"AST Tree - {display_name}")
                    from io import StringIO

                    out = StringIO()
                    print_ast(
                        res["tu"].cursor,
                        max_depth=(max_depth if max_depth > 0 else None),
                        filter_kinds=filter_kinds_set,
                        output=out,
                    )
                    ast_text = out.getvalue()

                    # Download + display
                    st.download_button(
                        label=f"Download AST Text - {display_name}",
                        data=ast_text,
                        file_name=f"{display_name}_ast.txt",
                        mime="text/plain",
                        key=f"download_ast_{idx}",
                    )
                    st.code(ast_text)
