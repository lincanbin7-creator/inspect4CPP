# modules/body_detector_module.py

import os
import streamlit as st
import tempfile
import json
from inspect4cpp.analyzers.body_detector import extract_function_body_features
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_body_detector_module():
    """
    Render the Body Detection interface in Streamlit.

    This module allows users to:
    - Upload a single C++ source file (.cpp or .h) or a .zip archive containing multiple files
    - Optionally provide Clang compilation flags (e.g. -std=c++17)
    - Extract metadata of all non-main function definitions from the codebase
    - View and download the formatted metadata in JSON or HTML format

    Files are parsed using Clang via the extract_function_body_features function,
    and output formatting is handled via json_output_to_html for HTML rendering.
    Input validation and guidance are included to support usability and robustness.
    """
    st.markdown(
        "<h2 style='text-align: center;'>Body Detector</h2>", unsafe_allow_html=True
    )

    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This page allows you to extract structural metadata from non-main C++ functions using inspect4C++.
        - You can upload a single `.cpp` file or a `.zip` archive containing multiple C++ files.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`
        3. Select output display format (JSON or HTML)
        4. Click "Start Analysis"
        5. View the extracted metadata and download as needed

        **Notes:**
        - Ensure that C++ files are placed correctly in the archive structure.
        - If required, include additional header paths using `-I` in the compilation flags.
        - This tool excludes the `main()` function and functions only declared in headers.
        """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp file or archive (.zip)",
        type=["cpp", "zip"],
        key="body_detector_uploader",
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
                import zipfile

                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                try:
                    filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
                except ValueError:
                    st.error("No .cpp or .h files found in the uploaded archive.")
                    return
                if not filepaths:
                    st.error("No .cpp or .h files found in the uploaded archive.")
                    return
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error(
                        "Only .cpp or .h files are supported. Please upload a valid file."
                    )
                    return
                filepaths = [input_path]

            clang_args = clang_args_input.strip().split() if clang_args_input else []

            st.info(f"Detected {len(filepaths)} file(s) for analysis")

            try:
                results = extract_function_body_features(tmpdir)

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
