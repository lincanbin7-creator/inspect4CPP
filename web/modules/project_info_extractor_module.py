# modules/project_info_extractor_module.py

import os
import tempfile
import zipfile
import json
import streamlit as st

from inspect4cpp.analyzers.project_info_extractor import extract_project_info
from inspect4cpp.utils.html_utils import render_project_info_html


def render_project_info_extractor_module():
    """
    Streamlit UI for extracting project-level metadata such as README, license, and GitHub stars.

    Supports both local .zip uploads and remote GitHub URLs.
    Offers HTML and JSON output options for inspection and export.
    """
    st.markdown(
        "<h2 style='text-align: center;'>Project Info Extractor</h2>",
        unsafe_allow_html=True,
    )

    # User guide section
    with st.expander("User Guide"):
        st.markdown(
            """
        **Purpose:**
        - Extract high-level documentation and metadata from a project.

        **Supports:**
        - Local `.zip` C++ projects
        - Remote GitHub repository URLs

        **Extracted Information:**
        - README contents
        - License type and full text
        - GitHub star count (for remote repos)

        **Instructions:**
        1. Upload a zipped folder or enter a GitHub URL
        2. Click **Start Extraction**
        3. Choose JSON or HTML to view/export
        """
        )

    tab1, tab2 = st.tabs(["Upload Zip", "GitHub URL"])
    project_info = None

    # --- Zip upload tab ---
    with tab1:
        uploaded_file = st.file_uploader("Upload a .zip file", type=["zip"])
        if uploaded_file:
            show_json = st.checkbox("Show JSON result", key="zip_json")
            show_html = st.checkbox("Show HTML report", key="zip_html")

            if st.button("Start Extraction", key="zip_extract"):
                with tempfile.TemporaryDirectory() as tmpdir:
                    zip_path = os.path.join(tmpdir, uploaded_file.name)
                    with open(zip_path, "wb") as f:
                        f.write(uploaded_file.read())
                    try:
                        with zipfile.ZipFile(zip_path, "r") as zip_ref:
                            zip_ref.extractall(tmpdir)
                        project_info = extract_project_info(tmpdir)
                    except Exception as e:
                        st.error(f"Extraction failed: {e}")

    # --- GitHub URL tab ---
    with tab2:
        github_url = st.text_input("Enter GitHub repository URL")
        if github_url:
            show_json = st.checkbox("Show JSON result", key="url_json")
            show_html = st.checkbox("Show HTML report", key="url_html")

            if st.button("Start Extraction", key="github_extract"):
                try:
                    project_info = extract_project_info(github_url)
                except Exception as e:
                    st.error(f"Extraction failed: {e}")

    # --- Output Section ---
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
            html = render_project_info_html(project_info)
            st.subheader("Project Info (HTML)")
            st.download_button(
                label="Download HTML Report",
                data=html,
                file_name="project_info.html",
                mime="text/html",
            )
            st.components.v1.html(html, height=600, scrolling=True)
