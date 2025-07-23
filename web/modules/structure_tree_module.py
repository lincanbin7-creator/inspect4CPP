# modules/structure_tree_module.py

import os
import json
import tempfile
import zipfile
import streamlit as st
from inspect4cpp.analyzers.structure_tree import build_directory_tree
from inspect4cpp.utils.html_utils import json_output_to_html

def render_structure_tree_module():
    """
    Render the Structure Tree module UI in Streamlit.

    This module allows users to:
    - Upload a zipped C++ project
    - Automatically extract and visualize the folder & file structure
    - View the result in JSON or HTML format
    - Download the structure tree output
    """
    st.markdown(
        "<h1 style='text-align: center; font-style: italic;'>inspect4C++</h1>",
        unsafe_allow_html=True
    )

    st.header("Structure Tree Generator")

    with st.expander("User Guide"):
        st.markdown("""
        **Overview:**
        - This tool generates a hierarchical structure tree of a source code repository.
        - Outputs include folders, files, and optionally basic file metadata.

        **Steps to Use:**
        1. Upload a `.zip` archive of your project directory
        2. Select output options: JSON and/or HTML
        3. Click "Generate Tree"
        4. View and download the result

        **Notes:**
        - Only `.zip` uploads are supported at the moment.
        - The tool parses all folders and files recursively.
        """)

    uploaded_file = st.file_uploader("Upload a zipped project (.zip)", type=["zip"])
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Generate Tree"):
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = os.path.join(tmpdir, uploaded_file.name)
            with open(zip_path, "wb") as f:
                f.write(uploaded_file.read())

            try:
                with zipfile.ZipFile(zip_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)

                # 👇 Use correct function name here
                result = build_directory_tree(tmpdir)

            except Exception as e:
                st.error(f"Structure tree generation failed: {e}")
                return

        if result:
            if show_json:
                st.subheader("Structure Tree (JSON)")
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(result, indent=2, ensure_ascii=False),
                    file_name="structure_tree.json",
                    mime="application/json"
                )
                st.json(result)

            if show_html:
                st.subheader("Structure Tree (HTML)")
                html = json_output_to_html(result)
                st.download_button(
                    label="Download HTML Report",
                    data=html,
                    file_name="structure_tree.html",
                    mime="text/html"
                )
                st.components.v1.html(html, height=400, scrolling=True)