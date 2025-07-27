"""
software_type_detector_module.py

Defines the Streamlit interface for the Software Type Detector component of inspect4C++.

Enables users to:
- Upload a zipped source code project
- Automatically classify the project as an application, library, package, script, or unknown
- Display and download results in JSON and/or HTML formats

Classification is based on heuristics over common build/config files (e.g., CMakeLists.txt, setup.py).
"""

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

    Provides an upload form for zipped projects, runs heuristics to determine the software type,
    and optionally displays the output in JSON and/or HTML formats.
    """
    st.markdown(
        "<h2 style='text-align: center;'>Software Type Detector</h2>",
        unsafe_allow_html=True,
    )

    # Expandable instructions section
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Automatically detect the type of a software project using static file-based heuristics.
        - Classifications include: `application`, `library`, `package`, `script`, or `unknown`.

        **Steps to Use:**
        1. Upload a `.zip` archive of your project directory
        2. (Optional) Select JSON or HTML format for viewing results
        3. Click “Start Analysis”
        4. Inspect or download the output

        **Detection Heuristics:**
        - `CMakeLists.txt`: Looks for `add_executable` or `add_library`
        - `Makefile`: Matches build/run targets
        - `setup.py` / `pyproject.toml`: Signals Python packages
        - `package.json`: Indicates Node.js packages or scripts
        - Shebang lines: Recognizes `.py`, `.sh`, etc.
        - If no patterns match, returns `unknown`

        **Notes:**
        - Only `.zip` uploads are supported
        - Remote GitHub URLs are not supported in this module
        """
        )

    uploaded_file = st.file_uploader("Upload a .zip archive", type=["zip"])
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    # Begin detection on user action
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded .zip file
            with open(zip_path, "wb") as f:
                f.write(uploaded_file.read())

            # Unpack and run detection
            try:
                with zipfile.ZipFile(zip_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)

                result = detect_software_type(tmpdir)
            except Exception as e:
                st.error(f"Detection failed: {e}")
                return

        # Output section
        if result:
            if show_json:
                st.subheader("Detected Software Type (JSON)")
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(result, indent=2, ensure_ascii=False),
                    file_name="software_type.json",
                    mime="application/json",
                )
                st.json(result)

            if show_html:
                st.subheader("Detected Software Type (HTML)")
                html = json_output_to_html(result)
                st.download_button(
                    label="Download HTML Report",
                    data=html,
                    file_name="software_type.html",
                    mime="text/html",
                )
                st.components.v1.html(html, height=400, scrolling=True)
