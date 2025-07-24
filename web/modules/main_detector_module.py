"""
main_detector_module.py

Streamlit interface for analyzing and detecting C++ `main()` functions.

Allows users to:
- Upload `.cpp`, `.h`, `.hpp`, or zipped C++ source files
- Automatically detect presence of `main()` functions
- Extract metadata including:
  - Position (line, column)
  - Called functions
  - Used variables
  - Return statement detection
- Visualize or download results as JSON or HTML

Intended for static analysis or refactoring insight in entry-point detection.

Components Used:
- `inspect4cpp.analyzers.main_detector.detect_main_functions`
- `inspect4cpp.utils.file_utils.collect_all_files`
- `inspect4cpp.utils.html_utils.json_output_to_html`
"""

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
    Render the Main Function Detector UI in Streamlit.

    Allows users to upload C++ source files or a zipped project to detect and analyze
    any `main()` function definitions. Extracted metadata includes function calls,
    variable usage, return presence, and code position.
    """
    # Page title
    st.markdown(
        "<h2 style='text-align: center;'>Main Function Detector</h2>",
        unsafe_allow_html=True,
    )

    # Usage instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Detects and analyzes C++ `main()` functions from uploaded source code.
        - Outputs structure and behavior metadata such as:
            - Line/column position
            - Called functions
            - Variable references
            - Return statement presence

        **Steps to Use:**
        1. Upload a `.cpp`, `.h`, `.hpp`, or `.zip` archive  
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`  
        3. **Click "Start Analysis"**  
        4. Select output format: JSON and/or HTML  
        5. View or download results

        **Notes:**
        - Only source files containing a `main()` function will produce results  
        - Ensure headers and source files are structured properly inside the zip  
        - Header paths can be specified using `-Ipath`  
        """
        )

    # File upload UI
    uploaded_file = st.file_uploader(
        "Upload a .cpp/.h/.hpp file or a .zip archive", type=["cpp", "h", "hpp", "zip"]
    )

    # Optional Clang flags
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # Output options
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file to disk
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle single file vs zipped archive
            if input_path.endswith(".zip"):
                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                project_dir = tmpdir
            else:
                # Move single file into a folder to simulate project structure
                single_dir = os.path.join(tmpdir, "single")
                os.makedirs(single_dir, exist_ok=True)
                os.rename(input_path, os.path.join(single_dir, uploaded_file.name))
                project_dir = single_dir

            # Parse Clang args
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            try:
                # Perform main function detection
                results = detect_main_functions(project_dir, clang_args=clang_args)

                if not results:
                    st.warning("No `main()` functions detected.")
                    return

                # JSON output section
                if show_json:
                    st.subheader("Main Function Info (JSON)")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(results, indent=2, ensure_ascii=False),
                        file_name="main_functions.json",
                        mime="application/json",
                    )
                    st.json(results)

                # HTML output section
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
