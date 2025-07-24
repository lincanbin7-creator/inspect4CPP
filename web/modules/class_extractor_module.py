"""
class_extractor_module.py

This module implements the Streamlit UI for extracting class and struct metadata
from C++ source code using the inspect4C++ toolkit.

Features:
- Upload `.cpp` files or zipped collections of `.cpp` files
- Optionally supply Clang compilation flags (e.g., `-std=c++17 -Iinclude`)
- Extract detailed class/struct definitions, including:
  - Methods and member variables
  - Inheritance information
  - Documentation (if available)
- Display results in JSON or HTML format with download options

Components Used:
- `inspect4cpp.analyzers.class_extractor.extract_classes`
- `inspect4cpp.utils.file_utils.collect_cpp_files`
- `inspect4cpp.utils.html_utils.json_output_to_html`
"""

import os
import json
import tempfile
import zipfile
import streamlit as st
from clang.cindex import Index
from inspect4cpp.analyzers.class_extractor import extract_classes
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html


def render_class_extractor_module():
    """
    Render the Class Extractor interface in Streamlit.

    Allows users to upload and analyze C++ `.cpp` files to extract class and
    struct definitions. Supports both individual `.cpp` files and zipped collections.
    """
    st.markdown(
        "<h2 style='text-align: center;'>Class Extractor</h2>",
        unsafe_allow_html=True
    )

    # Collapsible user guide section
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extract C++ class and struct metadata using inspect4C++
        - Supports `.cpp` files or `.zip` archives (containing `.cpp` files only)

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags (e.g. `-std=c++17`)
        3. Choose output format: JSON or HTML
        4. Click "Start Analysis"
        5. View and download extracted class information

        **Notes:**
        - Only `.cpp` source files are supported
        - Header files are ignored
        - Forward declarations and templates may be skipped
        """
        )

    # File upload control (only .cpp and .zip accepted)
    uploaded_file = st.file_uploader(
        "Upload a .cpp file or .zip archive",
        type=["cpp", "zip"],
        key="class_extractor_uploader",
    )

    # Optional Clang arguments
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )

    # Output format options
    show_json = st.checkbox("Show JSON result", value=False)
    show_html = st.checkbox("Show HTML report", value=False)

    if uploaded_file and st.button("Start Analysis"):
        # Create temporary directory for processing
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file to temp path
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle zip archive or single .cpp file
            if input_path.endswith(".zip"):
                try:
                    with zipfile.ZipFile(input_path, "r") as zip_ref:
                        zip_ref.extractall(tmpdir)
                except Exception as e:
                    st.error(f"Failed to extract zip archive: {e}")
                    return
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp",))
            else:
                if not input_path.endswith(".cpp"):
                    st.error("Only .cpp files are supported.")
                    return
                filepaths = [input_path]

            # Stop if no valid .cpp files found
            if not filepaths:
                st.error("No .cpp files found.")
                return

            # Parse Clang flags
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            st.info(f"Detected {len(filepaths)} file(s) for analysis")

            try:
                index = Index.create()
                all_classes = []

                # Parse each file and extract class definitions
                for filepath in filepaths:
                    tu = index.parse(filepath, args=clang_args)
                    if tu:
                        classes = extract_classes(tu.cursor, base_dir=tmpdir)
                        all_classes.extend(classes)

                # Display and offer JSON download
                if show_json:
                    st.subheader("JSON Result")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(all_classes, indent=2, ensure_ascii=False),
                        file_name="class_result.json",
                        mime="application/json",
                    )
                    st.json(all_classes)

                # Display and offer HTML download
                if show_html:
                    st.subheader("HTML Report")
                    html_content = json_output_to_html(all_classes)
                    st.download_button(
                        label="Download HTML Report",
                        data=html_content,
                        file_name="class_report.html",
                        mime="text/html",
                    )
                    st.components.v1.html(html_content, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Error analyzing files: {e}")
