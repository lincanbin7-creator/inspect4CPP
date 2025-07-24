# modules/inline_comment_extractor_module.py

import os
import json
import tempfile
import zipfile
import streamlit as st

from inspect4cpp.analyzers.inline_comment_extractor import extract_comments_from_files
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_inline_comment_extractor_module():
    """
    Render the Inline Comment Extractor interface using Clang AST.

    This tool allows users to:
    - Upload a single C++ file or a zip archive of files
    - Provide optional Clang flags (e.g., -std=c++17, -Iinclude)
    - Extract comments from class/function definitions using Clang's AST
    - Preview/download results in JSON and HTML formats
    """
    st.markdown(
        "<h2 style='text-align: center;'>Inline Comment Extractor</h2>",
        unsafe_allow_html=True,
    )

    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This module uses Clang's AST to extract inline documentation comments.
        - It detects class, struct, function, method, and constructor declarations.

        **Steps to Use:**
        1. Upload a `.cpp` or `.zip` file containing C++ source files
        2. (Optional) Enter Clang flags (e.g., `-std=c++17 -Iinclude`)
        3. Click "Start Analysis"
        4. View or download the structured comment data

        **Notes:**
        - Comments must be in raw format (e.g., `///`, `/** ... */`) and close to declarations.
        - Extraction uses Clang, so ensure headers/flags are correctly provided.
        """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp file or a .zip archive", type=["cpp", "h", "hpp", "zip"]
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
                    st.error("Only .cpp, .h, .hpp or .zip files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ files found.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            st.info(f"Found {len(filepaths)} file(s) for comment extraction")

            try:
                results = extract_comments_from_files(
                    filepaths, clang_args, base_dir=tmpdir
                )

                if show_json:
                    st.subheader("Inline Comments (JSON)")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(results, indent=2, ensure_ascii=False),
                        file_name="inline_comments.json",
                        mime="application/json",
                    )
                    st.json(results)

                if show_html:
                    st.subheader("Inline Comments (HTML)")
                    html = json_output_to_html(results)
                    st.download_button(
                        label="Download HTML Report",
                        data=html,
                        file_name="inline_comments.html",
                        mime="text/html",
                    )
                    st.components.v1.html(html, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Failed to analyze files: {e}")
