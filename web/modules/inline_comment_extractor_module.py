"""
inline_comment_extractor_module.py

Streamlit interface for extracting inline documentation comments from C++ source files
using Clang's AST via inspect4C++.

Features:
- Accepts a `.cpp` file or a `.zip` archive containing `.cpp`, `.h`, `.hpp` files
- Uses libclang to detect class/function/constructor comments
- Supports optional Clang compilation flags (e.g., -std=c++17, -Iinclude)
- Presents output as structured JSON or HTML for download or preview

Components Used:
- Developers who want to review or extract inline documentation in structured form

Key Dependencies:
- `inspect4cpp.analyzers.inline_comment_extractor.extract_comments_from_files`
- `inspect4cpp.utils.file_utils.collect_cpp_files`
- `inspect4cpp.utils.html_utils.json_output_to_html`
"""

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
    Render the Inline Comment Extractor UI in Streamlit.

    Users can upload C++ source files or zipped projects to extract inline
    documentation comments using libclang's AST. Output includes structured
    information about classes, structs, functions, and their associated comments.
    """
    # Page header
    st.markdown(
        "<h2 style='text-align: center;'>Inline Comment Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Expandable usage guide
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extracts inline documentation comments (e.g., `///`, `/** */`) from C++ code
        - Leverages Clang's AST to accurately match comments with declarations

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive (with `.cpp`, `.h`, or `.hpp` files)
        2. (Optional) Provide Clang flags like `-std=c++17 -Iinclude`
        3. Click "Start Analysis"
        4. Choose JSON or HTML format for viewing/downloading results

        **Notes:**
        - Only comments close to class/function/constructor definitions are extracted
        - Ensure header paths are included if needed using `-I` flags
        - libclang is used; syntax issues or missing includes may affect parsing
        """
        )

    # File upload interface
    uploaded_file = st.file_uploader(
        "Upload a .cpp file or a .zip archive",
        type=["cpp", "h", "hpp", "zip"],
    )

    # Optional Clang flags input
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # Output options
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    # Trigger analysis
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file to temporary location
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Unzip if needed
            if input_path.endswith(".zip"):
                try:
                    with zipfile.ZipFile(input_path, "r") as zip_ref:
                        zip_ref.extractall(tmpdir)
                except Exception as e:
                    st.error(f"Failed to extract zip file: {e}")
                    return
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h", ".hpp"))
            else:
                if not input_path.endswith((".cpp", ".h", ".hpp")):
                    st.error("Only .cpp, .h, .hpp or .zip files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ files found in the provided input.")
                return

            # Convert user input flags to list
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            st.info(f"Found {len(filepaths)} file(s) for comment extraction")

            try:
                # Run inline comment extractor
                results = extract_comments_from_files(
                    filepaths, clang_args=clang_args, base_dir=tmpdir
                )

                # JSON output
                if show_json:
                    st.subheader("Inline Comments (JSON)")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(results, indent=2, ensure_ascii=False),
                        file_name="inline_comments.json",
                        mime="application/json",
                    )
                    st.json(results)

                # HTML output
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
