# modules/function_extractor_module.py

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
    Streamlit UI for extracting function metadata from C++ source files.

    This tool enables users to:
    - Upload .cpp/.h or .zip C++ source files
    - Extract function signatures (excluding `main`) using Clang
    - View results in JSON or HTML format
    """
    st.markdown(
        "<h2 style='text-align: center;'>Function Extractor</h2>",
        unsafe_allow_html=True,
    )

    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This module parses C++ files to extract metadata of non-main functions.
        - Output includes function name, return type, parameters, and file location.

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, or `.zip` project archive
        2. Optionally enter Clang flags (e.g. `-std=c++17 -Iinclude`)
        3. Click "Start Analysis"
        4. Choose to view/download JSON or HTML results

        **Notes:**
        - The `main()` function and header-only declarations are excluded.
        """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp/.h file or .zip archive", type=["cpp", "h", "hpp", "zip"]
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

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
                st.error("No C++ source files found.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            st.info(f"Found {len(filepaths)} file(s) for function extraction.")

            all_results = {}
            try:
                for filepath in filepaths:
                    result = extract_functions_from_file(
                        filepath, clang_args=clang_args, base_dir=tmpdir
                    )
                    if result:
                        relpath = os.path.relpath(filepath, start=tmpdir)
                        all_results[relpath] = result

                if show_json:
                    st.subheader("Extracted Functions (JSON)")
                    st.download_button(
                        label="Download JSON",
                        data=json.dumps(all_results, indent=2, ensure_ascii=False),
                        file_name="functions.json",
                        mime="application/json",
                    )
                    st.json(all_results)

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
