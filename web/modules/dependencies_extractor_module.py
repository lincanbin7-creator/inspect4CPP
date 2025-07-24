"""
dependencies_extractor_module.py

This module implements the Streamlit UI for analyzing `#include`-based dependencies
across C++ source files using the Clang AST and inspect4C++.

Features:
- Upload `.cpp`, `.h`, `.hpp`, or zipped collections of C++ files
- Optionally specify Clang compilation flags (e.g., `-std=c++17`, `-Iinclude`)
- Automatically extract cross-file `#include` dependency relationships
- Visualize and export results in JSON or HTML format

Dependencies are resolved using Clang's preprocessing system rather than
simple string matching, allowing more robust and accurate detection.

Components Used:
- `inspect4cpp.analyzers.dependencies_extractor.extract_repo_dependencies`
- `inspect4cpp.utils.file_utils.collect_cpp_files`
- `inspect4cpp.utils.html_utils.json_output_to_html`
"""

import os
import json
import tempfile
import zipfile
import streamlit as st
from clang.cindex import Index
from inspect4cpp.analyzers.dependencies_extractor import extract_repo_dependencies
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_dependencies_extractor_module():
    """
    Render the Dependencies Extractor UI using Streamlit.

    Allows uploading C++ source files or a zipped project, and extracts
    cross-file include relationships using Clang AST preprocessing.

    Output can be viewed as JSON or HTML and downloaded for further use.
    """
    st.markdown(
        "<h2 style='text-align: center;'>Dependencies Extractor</h2>",
        unsafe_allow_html=True,
    )

    # User instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Analyze `#include` relationships between C++ files using Clang's AST.
        - Supports `.cpp`, `.h`, `.hpp`, or `.zip` archives containing C++ files.

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, `.hpp`, or `.zip` archive
        2. (Optional) Enter Clang compilation flags (e.g. `-std=c++17`)
        3. Choose output format: JSON or HTML
        4. Click "Start Analysis"
        5. View and export include dependency mappings

        **Notes:**
        - Uses Clang preprocessing (not regex) for accurate dependency resolution
        - Supports both source and header files, including `.hpp`
        """
        )

    # Upload input: supports .cpp, .h, .hpp and .zip
    uploaded_file = st.file_uploader(
        "Upload a .cpp, .h, .hpp file or a .zip archive",
        type=["cpp", "h", "hpp", "zip"],
        key="dependencies_extractor_uploader",
    )

    # Optional Clang flags
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # Output format options
    show_json = st.checkbox("Show JSON result", value=False)
    show_html = st.checkbox("Show HTML report", value=False)

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle .zip archive or single file
            if input_path.endswith(".zip"):
                try:
                    with zipfile.ZipFile(input_path, "r") as zip_ref:
                        zip_ref.extractall(tmpdir)
                except Exception as e:
                    st.error(f"Failed to extract zip archive: {e}")
                    return
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h", ".hpp"))
            else:
                if not input_path.endswith((".cpp", ".h", ".hpp")):
                    st.error("Only .cpp, .h, or .hpp files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No supported C++ files found for analysis.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            st.info(f"Found {len(filepaths)} file(s) for dependency analysis")

            try:
                # Perform extraction via Clang
                result = extract_repo_dependencies(tmpdir)

                # JSON output
                if show_json:
                    st.subheader("Dependency Graph (JSON)")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(result, indent=2, ensure_ascii=False),
                        file_name="dependencies.json",
                        mime="application/json",
                    )
                    st.json(result)

                # HTML output
                if show_html:
                    st.subheader("Dependency Report (HTML)")
                    html = json_output_to_html(result)
                    st.download_button(
                        label="Download HTML Report",
                        data=html,
                        file_name="dependencies_report.html",
                        mime="text/html",
                    )
                    st.components.v1.html(html, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Error during dependency extraction: {e}")
