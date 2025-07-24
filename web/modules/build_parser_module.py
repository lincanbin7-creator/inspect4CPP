"""
build_parser_module.py

This module implements the Streamlit interface for inspecting C++ build configuration files 
(CMakeLists.txt or Makefile) using inspect4C++. It allows users to:

- Upload a `.zip` archive containing a C++ project
- Automatically detect the project’s build root directory
- Parse build metadata via CMake or Makefile parsers
- Display and download the parsed output in JSON or HTML format

Supported features:
- Recursive search for CMakeLists.txt or Makefile
- Compatible with nested project structures
- Switchable output format (JSON / HTML)
- Graceful error handling for missing or malformed build files

Used Components:
- `inspect4cpp.analyzers.build_parser`: for parsing CMake/Makefile structures
- `inspect4cpp.utils.html_utils`: to convert parsed JSON to HTML reports
"""

import os
import json
import zipfile
import tempfile
import streamlit as st
from inspect4cpp.analyzers.build_parser import (
    parse_cmake_project,
    parse_makefile_project,
)
from inspect4cpp.utils.html_utils import json_output_to_html


def find_build_root(base_dir: str) -> str | None:
    """
    Recursively search for a directory containing either CMakeLists.txt or Makefile.

    Args:
        base_dir (str): The base directory in which to search.

    Returns:
        str | None: The path to the directory containing a build file,
                    or None if no build file is found.
    """
    for root, _, files in os.walk(base_dir):
        if "CMakeLists.txt" in files or "Makefile" in files:
            return root
    return None


def render_build_parser_module():
    """
    Render the Build File Parser interface in Streamlit.

    Allows users to:
    - Upload a zipped C++ project with build configuration files
    - Automatically detect and parse CMakeLists.txt or Makefile
    - Display extracted build information in JSON or HTML format
    - Download results for further inspection
    """
    st.markdown(
        "<h2 style='text-align: center;'>Build File Parser</h2>", unsafe_allow_html=True
    )

    # User instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Analyze C++ build configuration files using inspect4C++
        - Supported build formats: `CMakeLists.txt` and `Makefile`

        **Steps to Use:**
        1. Upload a `.zip` archive of your C++ project
        2. Select output display format (JSON or HTML)
        3. Click "Start Analysis"
        4. View and download the extracted build metadata

        **Notes:**
        - The archive can contain build files at any directory level
        - Both CMake and Makefile formats are supported recursively
        """
        )

    # Upload control
    uploaded_file = st.file_uploader(
        "Upload a .zip archive",
        type=["zip"],
        key="build_parser_uploader"
    )

    # Output format checkboxes
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Save uploaded zip
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Unzip project
            try:
                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
            except Exception as e:
                st.error(f"Failed to extract zip file: {e}")
                return

            # Locate build file
            build_root = find_build_root(tmpdir)
            if not build_root:
                st.error("No CMakeLists.txt or Makefile found in the archive.")
                return

            # Parse the build metadata
            try:
                if os.path.exists(os.path.join(build_root, "CMakeLists.txt")):
                    result = parse_cmake_project(build_root)
                elif os.path.exists(os.path.join(build_root, "Makefile")):
                    result = parse_makefile_project(build_root)
                else:
                    st.error("Build file found but could not be parsed.")
                    return

                # Display JSON output
                if show_json:
                    st.subheader("JSON Result")
                    st.download_button(
                        label="Download JSON Output",
                        data=json.dumps(result, indent=2),
                        file_name="build_metadata.json",
                        mime="application/json",
                        key="json_download_btn",
                    )
                    st.json(result)

                # Display HTML output
                if show_html:
                    st.subheader("HTML Report")
                    html_content = json_output_to_html(result)
                    st.download_button(
                        label="Download HTML Report",
                        data=html_content,
                        file_name="build_report.html",
                        mime="text/html",
                        key="html_download_btn",
                    )
                    st.components.v1.html(html_content, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Error parsing build configuration: {e}")