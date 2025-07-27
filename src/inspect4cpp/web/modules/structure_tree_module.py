"""
structure_tree_module.py

This module defines the Streamlit interface for generating a structure tree
from a zipped source project.

It enables users to:
- Upload a `.zip` archive of a C++ project
- Recursively analyze the directory structure
- Display the folder-file tree in JSON or HTML format
- Download the tree as a structured report

The directory tree is built using inspect4cpp.analyzers.structure_tree,
and rendered in Streamlit via download buttons and formatted preview.
"""

import os
import json
import tempfile
import zipfile
import streamlit as st
from inspect4cpp.analyzers.structure_tree import build_directory_tree
from inspect4cpp.utils.html_utils import json_output_to_html


def render_structure_tree_module():
    """
    Render the Structure Tree Generator interface in Streamlit.

    Offers a way to visualize the hierarchical file/folder structure of
    a zipped project archive.

    UI Features:
    - File uploader for zipped source project
    - JSON and HTML output toggles
    - Tree view display and export buttons
    """
    st.markdown(
        "<h2 style='text-align: center;'>Structure Tree Generator</h2>",
        unsafe_allow_html=True,
    )

    # Expandable instructions section
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Generate a folder/file structure tree from a zipped source project.
        - Helps visualize directory layout and hierarchy.

        **Steps to Use:**
        1. Upload a `.zip` archive of your project directory
        2. (Optional) Select whether to display the result as JSON and/or HTML
        3. Click "Start Analysis"
        4. View and download the structured result

        **Notes:**
        - Only `.zip` uploads are supported
        - The tree includes all nested folders and files recursively
        """
        )

    # File upload input
    uploaded_file = st.file_uploader("Upload a .zip archive", type=["zip"])
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    # Run when button is clicked
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = os.path.join(tmpdir, uploaded_file.name)

            # Save the uploaded zip to disk
            with open(zip_path, "wb") as f:
                f.write(uploaded_file.read())

            try:
                # Unpack zip archive
                with zipfile.ZipFile(zip_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)

                # Build the structure tree
                result = build_directory_tree(tmpdir)

            except Exception as e:
                st.error(f"Structure tree generation failed: {e}")
                return

        # Display and export results
        if result:
            if show_json:
                st.subheader("Structure Tree (JSON)")
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(result, indent=2, ensure_ascii=False),
                    file_name="structure_tree.json",
                    mime="application/json",
                )
                st.json(result)

            if show_html:
                st.subheader("Structure Tree (HTML)")
                html = json_output_to_html(result)
                st.download_button(
                    label="Download HTML Report",
                    data=html,
                    file_name="structure_tree.html",
                    mime="text/html",
                )
                st.components.v1.html(html, height=400, scrolling=True)
