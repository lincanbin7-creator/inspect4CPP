# modules/main_detector_module.py

import os
import json
import tempfile
import zipfile
import streamlit as st

from inspect4cpp.analyzers.main_detector import detect_main_functions
from inspect4cpp.utils.file_utils import collect_all_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_main_detector_module():
    """
    Streamlit UI for detecting `main()` functions and extracting structural features.

    This tool allows users to:
    - Upload .cpp/.h or .zip archives of C++ source files
    - Detect `main()` functions and analyze key features (called functions, variables, returns)
    - View results as JSON or HTML
    """
    st.markdown(
        "<h2 style='text-align: center;'>Main Function Detector</h2>",
        unsafe_allow_html=True,
    )

    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This module analyzes your C++ files to detect `main()` functions.
        - For each `main`, it extracts:
            - Line and column position
            - Called functions
            - Used variables
            - Whether it has a return statement

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, or `.zip` C++ project
        2. Click "Start Analysis"
        3. View or download JSON/HTML results

        **Note:**
        - Only files with a `main()` function will produce results.
        """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp/.h file or a .zip archive", type=["cpp", "h", "hpp", "zip"]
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
                project_dir = tmpdir
            else:
                # Single file use case
                project_dir = tmpdir
                os.makedirs(os.path.join(tmpdir, "single"), exist_ok=True)
                os.rename(
                    input_path, os.path.join(tmpdir, "single", uploaded_file.name)
                )
                project_dir = os.path.join(tmpdir, "single")

            try:
                results = detect_main_functions(project_dir)

                if not results:
                    st.warning("No `main()` functions detected.")
                    return

                if show_json:
                    st.subheader("Main Function Info (JSON)")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(results, indent=2, ensure_ascii=False),
                        file_name="main_functions.json",
                        mime="application/json",
                    )
                    st.json(results)

                if show_html:
                    st.subheader("Main Function Info (HTML)")
                    html = json_output_to_html(results)
                    st.download_button(
                        label="Download HTML Report",
                        data=html,
                        file_name="main_functions.html",
                        mime="text/html",
                    )
                    st.components.v1.html(html, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Failed to extract main functions: {e}")
