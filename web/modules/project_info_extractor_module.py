"""
project_info_extractor_module.py

Streamlit interface for extracting high-level project metadata.

This module enables users to:
- Upload a local zipped C++ project, or input a GitHub repository URL
- Extract README content, license information, and GitHub star count
- View results as structured JSON or formatted HTML

The backend uses inspect4cpp.analyzers.project_info_extractor for parsing and
metadata retrieval, and renders results via HTML or JSON views.
"""

import os
import json
import tempfile
import zipfile
import streamlit as st

from inspect4cpp.analyzers.project_info_extractor import extract_project_info
from inspect4cpp.utils.html_utils import render_project_info_html


def render_project_info_extractor_module():
    """
    Render the Project Info Extractor interface in Streamlit.

    Allows users to provide a local `.zip` project or GitHub URL to extract:
    - README content
    - License type and content
    - GitHub stars (for remote repos)

    Output options include:
    - Downloadable JSON
    - Downloadable HTML with styled formatting
    """
    st.markdown(
        "<h2 style='text-align: center;'>Project Info Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Expandable instructions section
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extract project-level metadata such as README, license, and stars.

        **Input Options:**
        - Local `.zip` C++ project
        - GitHub repository URL

        **Steps to Use:**
        1. Upload a zipped project folder or enter a GitHub repo URL
        2. Click "Start Extraction"
        3. View or download JSON or HTML results

        **Notes:**
        - License types are inferred heuristically
        - GitHub stars are only shown for valid public repositories
        """
        )

    # Tabbed interface for Zip or GitHub input
    tab1, tab2 = st.tabs(["Upload Zip", "GitHub URL"])
    project_info = None

    # Zip file input
    with tab1:
        uploaded_file = st.file_uploader("Upload a .zip archive", type=["zip"])
        show_json = st.checkbox("Show JSON result", key="zip_json")
        show_html = st.checkbox("Show HTML report", key="zip_html")

        if uploaded_file and st.button("Start Extraction", key="zip_extract"):
            with tempfile.TemporaryDirectory() as tmpdir:
                try:
                    zip_path = os.path.join(tmpdir, uploaded_file.name)
                    with open(zip_path, "wb") as f:
                        f.write(uploaded_file.read())

                    with zipfile.ZipFile(zip_path, "r") as zip_ref:
                        zip_ref.extractall(tmpdir)

                    project_info = extract_project_info(tmpdir)

                except Exception as e:
                    st.error(f"Failed to extract project info: {e}")

    # GitHub URL input
    with tab2:
        github_url = st.text_input("Enter GitHub repository URL")
        show_json = st.checkbox("Show JSON result", key="url_json")
        show_html = st.checkbox("Show HTML report", key="url_html")

        if github_url and st.button("Start Extraction", key="github_extract"):
            try:
                project_info = extract_project_info(github_url)
            except Exception as e:
                st.error(f"Failed to extract project info: {e}")

    # Output Section
    if project_info:
        if show_json:
            st.subheader("Project Info (JSON)")
            st.download_button(
                label="Download JSON",
                data=json.dumps(project_info, indent=2, ensure_ascii=False),
                file_name="project_info.json",
                mime="application/json",
            )
            st.json(project_info)

        if show_html:
            st.subheader("Project Info (HTML)")
            html = render_project_info_html(project_info)
            st.download_button(
                label="Download HTML Report",
                data=html,
                file_name="project_info.html",
                mime="text/html",
            )
            st.components.v1.html(html, height=600, scrolling=True)
