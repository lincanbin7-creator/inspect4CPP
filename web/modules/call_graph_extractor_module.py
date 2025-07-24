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

    # Deduplicate callees (optional but recommended)
    for caller in merged:
        merged[caller] = list(set(merged[caller]))

    return merged


def render_call_graph_module():
    """
    Main Streamlit rendering function for the Call Graph Extractor UI.

    Workflow:
        1. User uploads a single .cpp file or .zip archive of multiple C++ files
        2. User specifies Clang compilation flags (e.g. -std=c++17 -Iinclude)
        3. Each file is parsed via libclang to extract function call relationships
        4. All call graphs are merged into a unified graph
        5. User can view or download the result as JSON or HTML

    Uses:
        - clang.cindex for AST parsing
        - extract_call_graph() for per-file graph extraction
        - json_output_to_html() for HTML export
    """
    # Page title
    st.markdown(
        "<h2 style='text-align: center;'>Call Graph Extractor</h2>",
        unsafe_allow_html=True,
    )

    # Collapsible user instructions
    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This page allows you to extract static call graphs from C++ source code using inspect4C++.
        - You can upload a single `.cpp` file or a `.zip` archive containing multiple `.cpp`/`.h` files.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`
        3. Choose whether to view the call graph in JSON or HTML format
        4. Click "Start Analysis"
        5. View the extracted call graph and download it if needed

        **Notes:**
        - Ensure that C++ files are organized correctly inside the archive.
        - If your project uses headers from custom directories, include them with `-I` flags.

        **Example Clang Flags:**
        ```
        -std=c++17 -Iinclude -Isrc/common
        ```
        """
        )

    # UI inputs
    uploaded_file = st.file_uploader(
        "Upload a .cpp or .zip archive", type=["cpp", "zip"]
    )
    clang_args_input = st.text_input(
        "Clang flags (e.g. -std=c++17 -Iinclude)", value="-std=c++17"
    )
    show_json = st.checkbox("Show JSON result", value=True)
    show_html = st.checkbox("Show HTML report", value=False)

    if uploaded_file and st.button("Start Analysis"):
        # Create a temporary workspace to extract and process files
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            # Unzip .zip archive if provided
            if input_path.endswith(".zip"):
                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
            else:
                # Single file
                if not input_path.endswith((".cpp", ".h")):
                    st.error("Only .cpp or .h files are supported.")
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ files found.")
                return

            # Convert text input flags to list
            clang_args = clang_args_input.strip().split() if clang_args_input else []

            st.info(f"Found {len(filepaths)} C++ files for analysis.")

            try:
                index = Index.create()
                results_per_file = {}

                # Parse each file separately, extract call graph
                for file in filepaths:
                    tu = index.parse(file, args=clang_args)
                    if not tu:
                        continue
                    graph = extract_call_graph(tu.cursor)
                    results_per_file[os.path.basename(file)] = graph

                # Merge per-file graphs into global graph
                merged_results = merge_call_graphs(results_per_file)

                # Display JSON
                if show_json:
                    st.subheader("Merged Call Graph (JSON)")
                    st.download_button(
                        label="Download Merged JSON",
                        data=json.dumps(merged_results, indent=2, ensure_ascii=False),
                        file_name="call_graph_merged.json",
                        mime="application/json",
                    )
                    st.json(merged_results)

                # Display HTML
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
                # Catch and show parsing errors (common if headers missing or syntax wrong)
                st.error(f"Call graph extraction failed: {e}")
