# modules/ast_parser_module.py

import os
import json
import streamlit as st
import tempfile
from inspect4cpp.analyzers.ast_parser import parse_cpp_file, print_ast
from inspect4cpp.utils.file_utils import collect_cpp_files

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

    This module allows users to:
    - Upload a single C++ source file (.cpp or .h) or a .zip archive containing multiple files
    - Optionally provide Clang compilation flags (e.g. -std=c++17)
    - Filter the types of AST nodes to display (e.g. functions, classes)
    - Control the maximum depth of the AST output
    - View and download the formatted AST tree per file

    Files are parsed using Clang via the parse_cpp_file function, and displayed using print_ast.
    Input validation and user guidance are included to enhance usability and prevent runtime errors.
    """
    st.markdown(
        """
        <h1 style='text-align: center; font-style: italic;'>inspect4C++</h1>
        """,
        unsafe_allow_html=True
    )

    st.header("AST Parser")

    with st.expander("User Guide"):
        st.markdown("""
        **Overview:**
        - This page allows you to explore the AST (Abstract Syntax Tree) generated from C++ source code using inspect4C++.
        - You can upload a single `.cpp` file or a `.zip` archive containing multiple C++ files.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`
        3. Choose the maximum AST depth and node kinds you wish to filter (e.g. function, class)
        4. Click "Start Analysis"
        5. View the AST tree or download it as a text file

        **Notes:**
        - Ensure that C++ files are placed correctly in the archive structure.
        - If required, include additional header paths using `-I` in the compilation flags.

        **Example Clang Flags:**
        ```
        -std=c++17 -Iinclude -Isrc/common
        ```
        """)

    uploaded_file = st.file_uploader("Upload a .cpp file or archive (.zip)", type=["cpp", "zip"])
    clang_args_input = st.text_input("Clang compilation flags (e.g. -std=c++17 -Iinclude)", value="")
    max_depth = st.slider("Maximum AST depth (0 = unlimited)", 0, 20, 10)
    filter_kinds = st.multiselect("Filter AST node kinds", list(KIND_MAP.keys()), default=["function", "class"])

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            if input_path.endswith(".zip"):
                import zipfile
                with zipfile.ZipFile(input_path, 'r') as zip_ref:
                    zip_ref.extractall(tmpdir)
                try:
                    filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
                except ValueError:
                    st.error("No .cpp or .h files found in the uploaded archive. Please ensure your .zip contains C++ source files.")
                    return
                if not filepaths:
                    st.error("No .cpp or .h files found in the uploaded archive.")
                    return
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error("Only .cpp or .h files are supported. Please upload a valid file.")
                    return
                filepaths = [input_path]

            clang_args = clang_args_input.strip().split() if clang_args_input else []

            filter_kinds_set = {
                getattr(__import__('clang.cindex').cindex.CursorKind, KIND_MAP[k])
                for k in filter_kinds
            } if filter_kinds else None

            st.info(f"Detected {len(filepaths)} file(s) for analysis")

            for idx, file in enumerate(filepaths):
                res = parse_cpp_file(
                    filepath=file,
                    clang_args=clang_args,
                    check_only=False,
                    verbose=True,
                    show_ast=False
                )

                display_name = os.path.basename(file)
                if res.get("tu"):
                    st.subheader(f"AST Tree - {display_name}")
                    from io import StringIO
                    out = StringIO()
                    print_ast(
                        res["tu"].cursor,
                        max_depth=(max_depth if max_depth > 0 else None),
                        filter_kinds=filter_kinds_set,
                        output=out
                    )
                    ast_text = out.getvalue()
                    st.code(ast_text)

                    st.download_button(
                        label=f"Download AST Text - {display_name}",
                        data=ast_text,
                        file_name=f"{display_name}_ast.txt",
                        mime="text/plain",
                        key=f"download_ast_{idx}"
                    )