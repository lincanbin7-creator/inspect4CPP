"""
metadata_extractor_module.py

Streamlit interface for extracting structural metadata from C++ source code
using Clang AST. It enables analysis of functions, classes, structs, enums,
and global variables.

Features:
- Upload C++ files (`.cpp`, `.h`, `.hpp`) or zipped collections of them
- Specify Clang compilation flags
- Extract and summarize code-level metadata from Clang AST
- View results as JSON or HTML reports

Components Used:
- `inspect4cpp.analyzers.metadata_extractor.extract_metadata_from_ast`
- `inspect4cpp.utils.file_utils.collect_cpp_files`
- `inspect4cpp.utils.html_utils.json_output_to_html`
"""

import os
import json
import tempfile
import zipfile
import streamlit as st
from clang.cindex import Index

from inspect4cpp.analyzers.metadata_extractor import extract_metadata_from_ast
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_metadata_extractor_module():
    """
    Render the Metadata Extractor UI.

    This tool allows users to upload C++ source files and extract structural
    metadata (functions, classes, structs, enums, globals) using Clang's AST.
    Results can be viewed or downloaded as JSON or HTML.
    """

    # Page header
    st.markdown(
        "<h2 style='text-align: center;'>Metadata Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Help / Usage instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extracts structural metadata from C++ files using Clang's AST
        - Supports the following constructs:
            - Global functions
            - Structs and their members
            - Classes and member methods/fields
            - Global variables
            - Enums and enumerators

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, `.hpp` file or a `.zip` archive containing them
        2. (Optional) Provide Clang compilation flags (e.g., `-std=c++17 -Iinclude`)
        3. Click “Start Analysis”
        4. Select output format: JSON and/or HTML
        5. View or download the extracted metadata

        **Notes:**
        - Files must be valid C++ source code
        - If using headers only, ensure proper Clang arguments are provided (e.g., include paths)
        - ZIP archives should preserve folder structure if includes are relative
        """
        )

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload a .cpp/.h/.hpp file or a .zip archive",
        type=["cpp", "h", "hpp", "zip"],
        key="metadata_extractor_uploader",
    )

    # Clang compilation flags (user-defined)
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)"
    )

    # Output format toggles
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    # Start analysis when user clicks button
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Determine file input type and collect source files
            if input_path.endswith(".zip"):
                try:
                    with zipfile.ZipFile(input_path, "r") as zip_ref:
                        zip_ref.extractall(tmpdir)
                except Exception as e:
                    st.error(f"Failed to extract ZIP archive: {e}")
                    return

                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h", ".hpp"))
            else:
                if not input_path.endswith((".cpp", ".h", ".hpp")):
                    st.error("Only .cpp, .h, .hpp or .zip files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.warning("No valid C++ files found.")
                return

            # Prepare for analysis
            clang_args = clang_args_input.strip().split() if clang_args_input else []
            all_results = {}

            # Analyze each file using Clang AST
            for filepath in filepaths:
                try:
                    index = Index.create()
                    tu = index.parse(filepath, args=clang_args)

                    # Extract metadata from AST
                    metadata = extract_metadata_from_ast(tu.cursor, base_dir=tmpdir)

                    # Only include files with results
                    if metadata and any(metadata.values()):
                        relpath = os.path.relpath(filepath, start=tmpdir)
                        all_results[relpath] = metadata
                except Exception as e:
                    st.warning(f"Failed to parse {filepath}: {e}")

            if not all_results:
                st.warning("No metadata extracted.")
                return

            # JSON output section
            if show_json:
                st.subheader("Extracted Metadata (JSON)")
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(all_results, indent=2, ensure_ascii=False),
                    file_name="metadata.json",
                    mime="application/json",
                )
                st.json(all_results)

            # HTML output section
            if show_html:
                st.subheader("Extracted Metadata (HTML)")
                html = json_output_to_html(all_results)
                st.download_button(
                    label="Download HTML Report",
                    data=html,
                    file_name="metadata.html",
                    mime="text/html",
                )
                st.components.v1.html(html, height=600, scrolling=True)
