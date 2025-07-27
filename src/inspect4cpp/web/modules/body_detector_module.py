"""
body_detector_module.py

This module provides a Streamlit interface for the Body Detector component of inspect4C++.

Features:
- Upload C++ source files individually or as a .zip archive
- Specify optional Clang compilation flags (e.g. -std=c++17, -I include/)
- Automatically extracts metadata of all user-defined (non-main) functions
- Display and download results in JSON and/or HTML format

Internally, function metadata is extracted using Clang through
`inspect4cpp.analyzers.body_detector.extract_function_body_features`, and
rendered as HTML via `inspect4cpp.utils.html_utils.json_output_to_html`.
"""

import os
import streamlit as st
import tempfile
import json
from inspect4cpp.analyzers.body_detector import extract_function_body_features
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_body_detector_module():
    """
    Render the Body Detector interface in Streamlit.

    Provides a form-based UI for uploading and analyzing C++ files to extract
    non-main function body metadata.

    Functionality:
    - Accepts single .cpp/.h files or zipped C++ codebases
    - Accepts optional Clang arguments (e.g. include paths, language standard)
    - Extracts structured metadata from function definitions (excluding main)
    - Displays metadata in JSON or HTML formats with download support
    """
    st.markdown(
        "<h2 style='text-align: center;'>Body Detector</h2>", unsafe_allow_html=True
    )

    # Collapsible user guide
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extract structural metadata from user-defined (non-main) C++ functions.
        - Supports single file upload or zipped multiple-file projects.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`
        3. Select desired output formats (JSON / HTML)
        4. Click "Start Analysis" to extract and view results
        5. View or download the extracted metadata

        **Notes:**
        - `main()` and header-only declarations are excluded
        - Header paths can be specified using `-Ipath`
        """
        )

    # Upload and user inputs
    uploaded_file = st.file_uploader(
        "Upload a .cpp file or a .zip archive",
        type=["cpp", "zip"],
        key="body_detector_uploader",
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # Output format options
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    # Trigger analysis
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file temporarily
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle archive vs single file
            if input_path.endswith(".zip"):
                import zipfile

                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)

                try:
                    filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
                except ValueError:
                    st.error("No .cpp or .h files found in the uploaded archive.")
                    return

                if not filepaths:
                    st.error("No .cpp or .h files found after extraction.")
                    return
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error("Only .cpp or .h files are supported.")
                    return
                filepaths = [input_path]

            # Parse optional Clang args
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            st.info(f"Detected {len(filepaths)} file(s) for analysis")

            try:
                # Perform function body extraction
                results = extract_function_body_features(tmpdir)

                # Show JSON view and download
                if show_json:
                    st.subheader("JSON Result")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(results, indent=2, ensure_ascii=False),
                        file_name="body_result.json",
                        mime="application/json",
                        key="json_download_btn",
                    )
                    st.json(results)

                # Show HTML view and download
                if show_html:
                    st.subheader("HTML Report")
                    html_content = json_output_to_html(results)
                    st.download_button(
                        label="Download HTML Report",
                        data=html_content,
                        file_name="body_report.html",
                        mime="text/html",
                        key="html_download_btn",
                    )
                    st.components.v1.html(html_content, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Error analysing files: {e}")
