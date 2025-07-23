# modules/software_type_detector_module.py

import os
import json
import tempfile
import zipfile
import streamlit as st
from inspect4cpp.analyzers.software_type_detector import detect_software_type
from inspect4cpp.utils.html_utils import json_output_to_html


def render_software_type_detector_module():
    """
    Render the Software Type Detector interface in Streamlit.

    This module allows users to:
    - Upload a zipped project folder containing source code
    - Automatically classify the software type based on heuristics
    - Choose to display the output in JSON or HTML format
    - Download the result as a file

    Classification types include:
    - application, library, package, script, or unknown
    """
    st.markdown(
        "<h1 style='text-align:center; font-style:italic;'>inspect4C++</h1>",
        unsafe_allow_html=True
    )

    st.header("Software Type Detector")

    with st.expander("User Guide"):
        st.markdown("""
        **Overview:**
        - This tool classifies the software type of a given codebase using static heuristics.
        - Types include: `application`, `library`, `package`, `script`, or `unknown`.

        **Steps to Use:**
        1. Upload a `.zip` archive of your project
        2. (Optional) Select whether to display the results as JSON and/or HTML
        3. Click "Start Analysis"
        4. View results below and optionally download them

        **Heuristics Used:**
        - `CMakeLists.txt`: Checks for `add_executable` or `add_library`
        - `Makefile`: Checks for run targets or library-like targets
        - `package.json`: Looks for `bin` field or common Node.js structure
        - `setup.py` or `pyproject.toml`: Indicates Python packages
        - Script files: Detects `.py` or `.sh` files with shebang (`#!`) lines
        - If no patterns match, result is `unknown`

        **Notes:**
        - Only ZIP upload is supported in this module.
        - GitHub URL support was removed due to unreliability in detection.
        """)

    uploaded_file = st.file_uploader("Upload a zipped project (.zip)", type=["zip"])
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = os.path.join(tmpdir, uploaded_file.name)
            with open(zip_path, "wb") as f:
                f.write(uploaded_file.read())

            try:
                with zipfile.ZipFile(zip_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                result = detect_software_type(tmpdir)
            except Exception as e:
                st.error(f"Detection failed: {e}")
                return

        if result:
            if show_json:
                st.subheader("Detected Software Type (JSON)")
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(result, indent=2, ensure_ascii=False),
                    file_name="software_type.json",
                    mime="application/json"
                )
                st.json(result)

            if show_html:
                st.subheader("Detected Software Type (HTML)")
                html = json_output_to_html(result)
                st.download_button(
                    label="Download HTML Report",
                    data=html,
                    file_name="software_type.html",
                    mime="text/html"
                )
                st.components.v1.html(html, height=400, scrolling=True)