"""
function_extractor_module.py

Streamlit interface for extracting function-level metadata from C++ source code.

This component enables users to:
- Upload one or more `.cpp`, `.h`, `.hpp` files or zipped C++ projects
- Use Clang to extract non-main function definitions, including signatures and locations
- Preview results in JSON or HTML format
- Download structured metadata for documentation or analysis

Key Dependencies:
- `inspect4cpp.analyzers.function_extractor.extract_functions_from_file`
- `inspect4cpp.utils.file_utils.collect_cpp_files`
- `inspect4cpp.utils.html_utils.json_output_to_html`
"""

import os
import json
import tempfile
import zipfile
import streamlit as st

from inspect4cpp.analyzers.function_extractor import extract_functions_from_file
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_function_extractor_module():
    """
    Render the Function Extractor UI using Streamlit.

    Allows users to upload `.cpp`, `.h`, `.hpp`, or `.zip` files and extract
    non-main function metadata (name, return type, params, file location).

    Results are presented in JSON or HTML format with optional download.
    """
    # Page header
    st.markdown(
        "<h2 style='text-align: center;'>Function Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Instructions for users
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extracts metadata of non-`main()` C++ functions using inspect4C++ and Clang.
        - Supports single `.cpp`, `.h`, `.hpp` files or zipped projects with mixed C++ sources.

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, `.hpp`, or `.zip` file
        2. (Optional) Enter Clang compilation flags (e.g. `-std=c++17 -Iinclude`)
        3. Choose output format: JSON or HTML
        4. Click “Start Analysis”
        5. View or download extracted function metadata

        **Notes:**
        - The `main()` function is excluded from output
        - Only fully defined (not just declared) functions are captured
        - Forward declarations and template bodies may be skipped
        """
        )

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload a .cpp, .h, .hpp file or .zip archive", type=["cpp", "h", "hpp", "zip"]
    )

    # Optional Clang flags input
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # Output format toggles
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Save uploaded file to temp location
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle zip archive or single file input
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
                    st.error("Only .cpp, .h, .hpp, or .zip files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ source files found.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            st.info(f"Found {len(filepaths)} file(s) for function extraction.")

            all_results = {}
            try:
                for filepath in filepaths:
                    result = extract_functions_from_file(
                        filepath,
                        clang_args=clang_args,
                        base_dir=tmpdir,
                    )
                    if result:
                        relpath = os.path.relpath(filepath, start=tmpdir)
                        all_results[relpath] = result

                # JSON result section
                if show_json:
                    st.subheader("Extracted Functions (JSON)")
                    st.download_button(
                        label="Download JSON",
                        data=json.dumps(all_results, indent=2, ensure_ascii=False),
                        file_name="functions.json",
                        mime="application/json",
                    )
                    st.json(all_results)

                # HTML result section
                if show_html:
                    st.subheader("Extracted Functions (HTML)")
                    html = json_output_to_html(all_results)
                    st.download_button(
                        label="Download HTML Report",
                        data=html,
                        file_name="functions.html",
                        mime="text/html",
                    )
                    st.components.v1.html(html, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Failed to extract functions: {e}")
