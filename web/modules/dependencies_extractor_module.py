# modules/dependencies_extractor_module.py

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

    This tool allows users to:
    - Upload a .cpp/.h file or a .zip archive of multiple files
    - (Optionally) supply Clang flags (e.g. -std=c++17 -Iinclude)
    - Extract cross-file #include dependencies using Clang AST
    - View or download results as JSON or HTML reports
    """
    st.markdown(
        "<h2 style='text-align: center;'>Dependencies Extractor</h2>",
        unsafe_allow_html=True,
    )

    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This tool extracts `#include`-based dependencies from C++ files using Clang.
        - You can upload a `.cpp` file or a `.zip` archive containing multiple `.cpp` and `.h` files.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang flags, e.g. `-std=c++17 -Iinclude`
        3. Choose output format: JSON or HTML
        4. Click "Start Analysis"
        5. View and download extracted dependency information

        **Notes:**
        - Dependencies are resolved using Clang’s preprocessing, not raw regex.
        - The tool tracks which files are included by others.
        """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp file or .zip archive",
        type=["cpp", "zip"],
        key="dependencies_extractor_uploader",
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

            # Handle zip or single file input
            if input_path.endswith(".zip"):
                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error("Only .cpp or .h files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ files found for analysis.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            st.info(f"Found {len(filepaths)} file(s) for dependency analysis")

            try:
                result = extract_repo_dependencies(tmpdir)

                if show_json:
                    st.subheader("Dependency Graph (JSON)")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(result, indent=2, ensure_ascii=False),
                        file_name="dependencies.json",
                        mime="application/json",
                    )
                    st.json(result)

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
