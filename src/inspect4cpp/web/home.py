"""
home.py

Main Streamlit entry point for the inspect4C++ static analysis platform.

This script defines the web-based interface for navigating and executing
various static analysis modules on C++ codebases. The application offers:

- An overview page describing the tool’s functionality and usage
- A modular interface to run individual analysis tools such as AST parsing,
  metadata extraction, dependency tracing, and more

The sidebar includes a two-level navigation system:
  1. View selection (Overview or Analysis Modules)
  2. Module selection (if "Analysis Modules" is selected)

Each module's UI logic is rendered through its corresponding `render_..._module()` function.
"""

import os
import sys
from PIL import Image
from pathlib import Path
import streamlit as st
from streamlit_lottie import st_lottie
import requests

# Ensure src/ is on the import path (for importing inspect4cpp.*)
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Module imports
from modules.overview_module import render_overview_module
from modules.ast_parser_module import render_ast_parser_module
from modules.body_detector_module import render_body_detector_module
from modules.build_parser_module import render_build_parser_module
from modules.call_graph_extractor_module import render_call_graph_module
from modules.class_extractor_module import render_class_extractor_module
from modules.dependencies_extractor_module import render_dependencies_extractor_module
from modules.doxygen_parser_module import render_doxygen_parser_module
from modules.inline_comment_extractor_module import (
    render_inline_comment_extractor_module,
)
from modules.function_extractor_module import render_function_extractor_module
from modules.main_detector_module import render_main_detector_module
from modules.metadata_extractor_module import render_metadata_extractor_module
from modules.project_info_extractor_module import render_project_info_extractor_module
from modules.software_type_detector_module import render_software_type_detector_module
from modules.structure_tree_module import render_structure_tree_module
from modules.test_detector_module import render_test_detector_module

# ------------------------------------------------------------------------------
# Streamlit page configuration
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="inspect4C++",
    layout="wide",
)


# ------------------------------------------------------------------------------
# Load optional Lottie animation (cached)
# ------------------------------------------------------------------------------
@st.cache_data
def load_lottieurl(url: str):
    """
    Load a Lottie animation JSON from the given URL and cache the result.

    Args:
        url (str): URL pointing to a Lottie JSON.

    Returns:
        dict | None: Parsed JSON if the request succeeds, otherwise None.
    """
    try:
        r = requests.get(url)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


lottie_coding = load_lottieurl(
    "https://assets2.lottiefiles.com/packages/lf20_mznp4q.json"
)

# ------------------------------------------------------------------------------
# Sidebar layout and navigation
# ------------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent

with st.sidebar:
    # Logo display (safe path)
    logo_path = BASE_DIR / "assets" / "inspect4cpp_icon.png"
    logo = Image.open(logo_path)
    st.image(logo, width=200)

    # Primary view selection
    st.markdown("### Navigation")
    nav = st.radio("Select a view:", ["Overview", "Analysis Modules"])

    # Optional animation
    if lottie_coding:
        st_lottie(lottie_coding, height=150)

    # Module selection (only if user selects "Analysis Modules")
    module = None
    if nav == "Analysis Modules":
        st.markdown("### Modules")
        module = st.radio(
            "Select a module:",
            [
                "AST Parser",
                "Metadata Extractor",
                "Class Extractor",
                "Function Extractor",
                "Main Function Detector",
                "Body Detector",
                "Call Graph Extractor",
                "Inline Comment Extractor",
                "Project Info Extractor",
                "Build Parser",
                "Dependencies Extractor",
                "Structure Tree Generator",
                "Test Detector",
                "Software Type Detector",
                "Doxygen Parser",
            ],
        )

# ------------------------------------------------------------------------------
# Main page content dispatch
# ------------------------------------------------------------------------------
if nav == "Overview":
    render_overview_module()

elif nav == "Analysis Modules":
    if module == "AST Parser":
        render_ast_parser_module()
    elif module == "Metadata Extractor":
        render_metadata_extractor_module()
    elif module == "Class Extractor":
        render_class_extractor_module()
    elif module == "Function Extractor":
        render_function_extractor_module()
    elif module == "Main Function Detector":
        render_main_detector_module()
    elif module == "Body Detector":
        render_body_detector_module()
    elif module == "Call Graph Extractor":
        render_call_graph_module()
    elif module == "Inline Comment Extractor":
        render_inline_comment_extractor_module()
    elif module == "Project Info Extractor":
        render_project_info_extractor_module()
    elif module == "Build Parser":
        render_build_parser_module()
    elif module == "Dependencies Extractor":
        render_dependencies_extractor_module()
    elif module == "Structure Tree Generator":
        render_structure_tree_module()
    elif module == "Test Detector":
        render_test_detector_module()
    elif module == "Software Type Detector":
        render_software_type_detector_module()
    elif module == "Doxygen Parser":
        render_doxygen_parser_module()
