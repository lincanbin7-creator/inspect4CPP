import os
import json
import zipfile
import tempfile
import streamlit as st
from inspect4cpp.analyzers.build_parser import parse_cmake_project, parse_makefile_project
from inspect4cpp.utils.html_utils import json_output_to_html

def find_build_root(base_dir: str) -> str | None:
    """
    Recursively search for a directory containing either CMakeLists.txt or Makefile.

    Args:
        base_dir (str): Path to search.

    Returns:
        str | None: Path to directory containing a build file, or None if not found.
    """
    for root, _, files in os.walk(base_dir):
        if "CMakeLists.txt" in files or "Makefile" in files:
            return root
    return None

def render_build_parser_module():
    """
    Render the Build File Parser interface in Streamlit.

    This module allows users to:
    - Upload a zipped C++ project with CMakeLists.txt or Makefile
    - Automatically detect and parse build configurations
    - Display and download extracted metadata in JSON or HTML format

    The module supports both CMake and Makefile formats, and presents key build information such as targets, 
    source files, and dependencies. Users can toggle between JSON and HTML outputs for reporting.
    """
    st.markdown("""
        <h1 style='text-align: center; font-style: italic;'>inspect4C++</h1>
    """, unsafe_allow_html=True)

    st.header("Build File Parser")

    with st.expander("User Guide"):
        st.markdown("""
        **Overview:**
        - This page allows you to analyze C++ build configuration files using inspect4C++.
        - You can upload a `.zip` archive containing your C++ project with either a `CMakeLists.txt` or `Makefile`.

        **Steps to Use:**
        1. Upload a `.zip` archive of your C++ project
        2. Select output display format (JSON or HTML)
        3. Click "Start Analysis"
        4. View and download the extracted build metadata

        **Notes:**
        - The archive may contain build files at any directory level.
        - Supports both CMake and Makefile formats recursively.
        """)

    uploaded_file = st.file_uploader("Upload a zipped C++ project (.zip)", type=["zip"], key="build_parser_uploader")
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            try:
                with zipfile.ZipFile(input_path, 'r') as zip_ref:
                    zip_ref.extractall(tmpdir)
            except Exception as e:
                st.error(f"Failed to extract zip file: {e}")
                return

            build_root = find_build_root(tmpdir)
            if not build_root:
                st.error("No CMakeLists.txt or Makefile found in the archive.")
                return

            try:
                if os.path.exists(os.path.join(build_root, "CMakeLists.txt")):
                    result = parse_cmake_project(build_root)
                elif os.path.exists(os.path.join(build_root, "Makefile")):
                    result = parse_makefile_project(build_root)
                else:
                    st.error("Build file detected but could not be parsed.")
                    return

                if show_json:
                    st.subheader("JSON Result")
                    st.download_button(
                        label="Download JSON Output",
                        data=json.dumps(result, indent=2),
                        file_name="build_metadata.json",
                        mime="application/json",
                        key="json_download_btn"
                    )
                    st.json(result)

                if show_html:
                    st.subheader("HTML Report")
                    html_content = json_output_to_html(result)
                    st.download_button(
                        label="Download HTML Report",
                        data=html_content,
                        file_name="build_report.html",
                        mime="text/html",
                        key="html_download_btn"
                    )
                    st.components.v1.html(html_content, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Error parsing build configuration: {e}")