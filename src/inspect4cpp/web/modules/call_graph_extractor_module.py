"""
call_graph_module.py

This module provides a Streamlit interface for extracting and visualizing static function call graphs
from C++ source code using Clang-based parsing (via inspect4C++).

Features:
- Supports uploading single `.cpp` or `.zip` archives containing multiple C++ files
- Optionally specify Clang compilation flags for parsing (e.g., -std=c++17, -Iinclude)
- Extracts per-file call graphs using `clang.cindex`
- Merges all call graphs into one unified global call graph
- Supports JSON and HTML output formats for viewing and download

Components Used:
- `inspect4cpp.analyzers.call_graph_extractor.extract_call_graph`
- `inspect4cpp.utils.file_utils.collect_cpp_files`
- `inspect4cpp.utils.html_utils.json_output_to_html_with_titles`
"""

import os
import json
import tempfile
import zipfile
import streamlit as st
from clang.cindex import Index
from inspect4cpp.analyzers.call_graph_extractor import extract_call_graph
from inspect4cpp.utils.file_utils import collect_cpp_files
from inspect4cpp.utils.html_utils import json_output_to_html_with_titles


def merge_call_graphs(
    per_file_graphs: dict[str, dict[str, list[str]]],
) -> dict[str, list[str]]:
    """
    Merge multiple per-file call graphs into a single global call graph.

    Args:
        per_file_graphs (dict): Dictionary where each key is a filename,
                                and each value is a call graph dict for that file.

    Returns:
        dict: A single merged call graph combining all caller-callee relationships.
              Format: {caller_function_name: [list of callees]}
    """
    merged = {}
    for file_graph in per_file_graphs.values():
        for caller, callees in file_graph.items():
            merged.setdefault(caller, []).extend(callees)

    # Remove duplicate callees
    for caller in merged:
        merged[caller] = list(set(merged[caller]))

    return merged


def render_call_graph_module():
    """
    Render the Call Graph Extractor interface in Streamlit.

    Provides users with a UI to:
    - Upload a `.cpp` or `.zip` archive of C++ source files
    - Optionally enter Clang compilation flags
    - Extract static call graphs from source code
    - Merge and visualize the call graph as JSON or HTML
    """
    st.markdown(
        "<h2 style='text-align: center;'>Call Graph Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Usage instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - Extract static call graphs from C++ source code using inspect4C++.
        - Upload a `.cpp` file or a `.zip` archive with C++ files (`.cpp`, `.h`).

        **Steps to Use:**
        1. Upload your file(s)
        2. (Optional) Provide Clang compilation flags (e.g., `-std=c++17`)
        3. Choose output format(s): JSON and/or HTML
        4. Click "Start Analysis"
        5. View the merged call graph and download it if needed

        **Notes:**
        - Use `-I` flags to specify custom include directories
        - Output is based on static analysis; function pointers or templates may be missed
        """
        )

    # Upload input
    uploaded_file = st.file_uploader(
        "Upload a .cpp file or a .zip archive", type=["cpp", "zip"]
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)"
    )
    show_json = st.checkbox("Show JSON result", value=False)
    show_html = st.checkbox("Show HTML report", value=False)

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)

            # Save uploaded file to disk
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Handle single file or zip archive
            if input_path.endswith(".zip"):
                try:
                    with zipfile.ZipFile(input_path, "r") as zip_ref:
                        zip_ref.extractall(tmpdir)
                except Exception as e:
                    st.error(f"Failed to extract zip archive: {e}")
                    return
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error("Only .cpp or .h files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ files found for analysis.")
                return

            # Convert user input into clang arguments
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            st.info(f"Found {len(filepaths)} C++ file(s) for analysis.")

            try:
                index = Index.create()
                results_per_file = {}

                # Extract call graph for each file
                for file in filepaths:
                    tu = index.parse(file, args=clang_args)
                    if not tu:
                        continue
                    graph = extract_call_graph(tu.cursor)
                    results_per_file[os.path.basename(file)] = graph

                # Merge all call graphs
                merged_results = merge_call_graphs(results_per_file)

                # JSON Output
                if show_json:
                    st.subheader("Merged Call Graph (JSON)")
                    st.download_button(
                        label="Download Merged JSON",
                        data=json.dumps(merged_results, indent=2, ensure_ascii=False),
                        file_name="call_graph_merged.json",
                        mime="application/json",
                    )
                    st.json(merged_results)

                # HTML Output
                if show_html:
                    st.subheader("Merged Call Graph (HTML)")
                    html_content = json_output_to_html_with_titles(merged_results)
                    st.download_button(
                        label="Download HTML Report",
                        data=html_content,
                        file_name="call_graph_report.html",
                        mime="text/html",
                    )
                    st.components.v1.html(html_content, height=600, scrolling=True)

            except Exception as e:
                st.error(f"Call graph extraction failed: {e}")
