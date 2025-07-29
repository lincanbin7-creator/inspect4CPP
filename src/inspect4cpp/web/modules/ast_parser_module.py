"""
ast_parser_module.py

This module provides a Streamlit interface for the AST Parser component of inspect4C++.

Features:
- Upload individual C++ source files (.cpp, .h) or a .zip archive
- Specify optional Clang compilation flags (e.g. -std=c++17, -I include/)
- Filter AST nodes by kind (e.g. function, class)
- Limit tree traversal depth (0 = unlimited)
- Display and download results in JSON and/or HTML format

Internally, the AST is parsed using Clang via
`inspect4cpp.analyzers.ast_parser.parse_cpp_file` and rendered using
`extract_ast_summary` for JSON and `json_output_to_html` for HTML.
"""

import os
import json
import tempfile
import streamlit as st
from inspect4cpp.analyzers.ast_parser import parse_cpp_file, extract_ast_summary
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html
from clang.cindex import CursorKind


KIND_MAP = {
    "function": CursorKind.FUNCTION_DECL,
    "class": CursorKind.CLASS_DECL,
    "struct": CursorKind.STRUCT_DECL,
    "var": CursorKind.VAR_DECL,
    "enum": CursorKind.ENUM_DECL,
}


def render_ast_parser_module():
    """
    Render the AST Parser interface in Streamlit.

    Provides a form-based UI for uploading and analyzing C++ files to visualize
    their abstract syntax trees (ASTs) in structured JSON and HTML formats.
    """
    st.markdown(
        "<h2 style='text-align: center;'>AST Parser</h2>", unsafe_allow_html=True
    )

    with st.expander("User Guide"):
        st.markdown(
            """
            **Overview:**
            - Parse C++ source files into ASTs using inspect4C++.
            - Upload a `.cpp` file or `.zip` archive containing source/header files.

            **Steps to Use:**
            1. Upload a `.cpp` file or `.zip` archive
            2. (Optional) Enter Clang flags (e.g. `-std=c++17 -Iinclude`)
            3. Choose AST filters: node kinds and depth
            4. Select output formats (JSON, HTML)
            5. Click "Start Analysis" to view/download results

            **Notes:**
            - Tree depth 0 means unlimited
            - Header paths can be added via `-I` flags
            """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp file or a .zip archive", type=["cpp", "zip"]
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value="-std=c++17"
    )

    max_depth = st.slider("Maximum AST depth (0 = unlimited)", 0, 20, 0)
    filter_kinds = st.multiselect(
        "Filter AST node kinds", options=list(KIND_MAP.keys()), default=[]
    )

    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle archive or single file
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

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            filter_kinds_set = (
                {KIND_MAP[k] for k in filter_kinds} if filter_kinds else None
            )
            actual_depth = max_depth if max_depth > 0 else None

            st.info(f"Detected {len(filepaths)} file(s) for analysis")

            results = {}

            for file in filepaths:
                res = parse_cpp_file(
                    filepath=file,
                    clang_args=clang_args,
                    check_only=False,
                    verbose=False,
                    show_ast=False,
                )

                if not res.get("tu"):
                    st.warning(f"Failed to parse: {os.path.basename(file)}")
                    continue

                cursor = res["tu"].cursor
                summary = extract_ast_summary(
                    cursor, kinds=filter_kinds_set, max_depth=actual_depth
                )
                results[os.path.basename(file)] = summary

            # Show JSON
            if show_json:
                st.subheader("JSON Result")
                json_data = json.dumps(results, indent=2)
                st.download_button(
                    label="Download JSON Result",
                    data=json_data,
                    file_name="ast_result.json",
                    mime="application/json",
                    key="ast_json_download",
                )
                st.json(results)

            # Show HTML
            if show_html:
                st.subheader("HTML Report")
                html_data = json_output_to_html(results)
                st.download_button(
                    label="Download HTML Report",
                    data=html_data,
                    file_name="ast_report.html",
                    mime="text/html",
                    key="ast_html_download",
                )
                st.components.v1.html(html_data, height=600, scrolling=True)
