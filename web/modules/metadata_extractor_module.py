# modules/metadata_extractor_module.py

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
    Streamlit UI for extracting high-level C++ metadata using Clang AST.

    This tool allows users to:
    - Upload .cpp/.h/.zip files
    - Extract functions, classes, structs, globals, enums
    - View and download results in JSON or HTML format
    """
    st.markdown(
        "<h2 style='text-align: center;'>Metadata Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Expandable section with usage instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extracts metadata from C++ source code including:
            - Global functions
            - Structs and their members
            - Classes, methods, and member fields
            - Global variables
            - Enums and enumerators

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, or `.zip` file containing C++ code
        2. Optionally provide Clang compilation flags
        3. Click Start Analysis
        4. View or download results in JSON or HTML

        **Notes:**
        - Clang must be properly installed
        - Header-only files are supported
        """
        )

    # File upload UI
    uploaded_file = st.file_uploader(
        "Upload a .cpp/.h file or .zip archive", type=["cpp", "h", "hpp", "zip"]
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value="-std=c++17"
    )
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save the uploaded file to a temp location
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle .zip or single file input
            if input_path.endswith(".zip"):
                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h", ".hpp"))
            else:
                if not input_path.endswith((".cpp", ".h", ".hpp")):
                    st.error("Only .cpp, .h, .hpp, or .zip files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.warning("No valid C++ files found.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            all_results = {}

            for filepath in filepaths:
                try:
                    index = Index.create()
                    tu = index.parse(filepath, args=clang_args)

                    # Pass base_dir to convert location to relative path
                    metadata = extract_metadata_from_ast(tu.cursor, base_dir=tmpdir)

                    # Filter out empty results
                    if metadata and any(metadata.values()):
                        relpath = os.path.relpath(filepath, start=tmpdir)
                        all_results[relpath] = metadata

                except Exception as e:
                    st.warning(f"Failed to parse {filepath}: {e}")

            # Show message if no results
            if not all_results:
                st.warning("No metadata extracted.")
                return

            # Display results as JSON
            if show_json:
                st.subheader("Extracted Metadata (JSON)")
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(all_results, indent=2, ensure_ascii=False),
                    file_name="metadata.json",
                    mime="application/json",
                )
                st.json(all_results)

            # Display results as HTML report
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
