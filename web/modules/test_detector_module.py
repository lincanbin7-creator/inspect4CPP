# modules/test_detector_module.py
"""
Test Detector Module for inspect4C++

This Streamlit module provides an interface for detecting unit-test files and frameworks in a C/C++ project.

Features:
- Upload a ZIP archive of a C/C++ project
- Detect test-related source files and infer their test framework(s)
- Preview or download results in JSON and HTML formats

Core dependencies:
- `inspect4cpp.analyzers.test_detector.detect_tests_in_project` for scanning and detection
- `inspect4cpp.utils.html_utils.json_output_to_html` for HTML report generation

Usage example:
```python
from modules.test_detector_module import render_test_detector_module
# In your Streamlit app:
render_test_detector_module()
```
"""

import os
import json
import zipfile
import tempfile
import streamlit as st

from inspect4cpp.analyzers.test_detector import detect_tests_in_project
from inspect4cpp.utils.html_utils import json_output_to_html


def render_test_detector_module():
    """
    Render the Test Detector interface in Streamlit.

    This function provides:
    - Upload of a `.zip` archive containing a C/C++ project
    - Options to display results as JSON and/or HTML
    - A button to trigger test detection
    - Download links for JSON and HTML reports
    - Inline preview of the selected output formats
    """
    st.markdown(
        """
        <h1 style='text-align: center; font-style: italic;'>inspect4C++</h1>
        """,
        unsafe_allow_html=True
    )

    st.header("Test Detector")

    with st.expander("User Guide"):
        st.markdown(
            """
            **Overview:**
            - Analyze a C/C++ project archive to identify test files and frameworks.
            - Supported frameworks include: GoogleTest, Catch2, Boost.Test, Doctest, QtTest, CppUTest, Criterion, Unity, and custom patterns.

            **Steps to Use:**
            1. Upload a `.zip` archive of your C/C++ project
            2. (Optional) Check “Show JSON result” and/or “Show HTML report” to preview outputs
            3. Click Start Analysis
            4. View results below or download the JSON/HTML report

            **Output Fields:**
            - `test_files`: List of detected test file paths
            - `framework`: Dominant test framework in the project
            - `detected_macros`: List of matched test macros
            - `files_detail`: Per-file details including confidence, frameworks, includes, macros, custom signs
            - `framework_summary`: Counts of files per detected framework
            """
        )

    uploaded_file = st.file_uploader("Upload a zipped C++ project (.zip)", type=["zip"])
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
                result = detect_tests_in_project(tmpdir)
            except Exception as e:
                st.error(f"Test detection failed: {e}")
                return

        if result:
            if show_json:
                st.subheader("Test Detection Result (JSON)")
                json_data = json.dumps(result, indent=2, ensure_ascii=False)
                st.download_button(
                    label="Download JSON",
                    data=json_data,
                    file_name="test_detection.json",
                    mime="application/json"
                )
                st.json(result)

            if show_html:
                st.subheader("Test Detection Result (HTML)")
                html = json_output_to_html(result)
                st.download_button(
                    label="Download HTML Report",
                    data=html,
                    file_name="test_detection.html",
                    mime="text/html"
                )
                st.components.v1.html(html, height=400, scrolling=True)