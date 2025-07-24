# modules/class_extractor_module.py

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

    This module allows users to:
    - Upload a single C++ source file (.cpp or .h) or a .zip archive containing multiple files
    - Optionally provide Clang compilation flags (e.g. -std=c++17)
    - Extract class and struct definitions, including methods, members, inheritance, etc.
    - View and download the formatted metadata in JSON or HTML format
    """
    st.markdown(
        "<h2 style='text-align: center;'>Class Extractor</h2>", unsafe_allow_html=True
    )

    with st.expander("User Guide"):
        st.markdown(
            """
        **Overview:**
        - This page allows you to extract class and struct metadata from C++ source code using inspect4C++.
        - You can upload a single `.cpp` file or a `.zip` archive containing multiple `.cpp`/`.h` files.

        **Steps to Use:**
        1. Upload a `.cpp` file or `.zip` archive
        2. (Optional) Enter Clang compilation flags, e.g. `-std=c++17`
        3. Choose output format: JSON or HTML
        4. Click "Start Analysis"
        5. View and download the extracted class information

        **Notes:**
        - The extractor identifies class declarations with associated methods, members, and documentation.
        - Forward declarations are ignored.
        """
        )

    uploaded_file = st.file_uploader(
        "Upload a .cpp file or archive (.zip)",
        type=["cpp", "zip"],
        key="class_extractor_uploader",
    )
    clang_args_input = st.text_input(
        "Clang compilation flags (e.g. -std=c++17 -Iinclude)", value=""
    )
    show_json = st.checkbox("Show JSON result")
    show_html = st.checkbox("Show HTML report")

    if uploaded_file and st.button("Start Analysis"):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, uploaded_file.name)
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())

            if input_path.endswith(".zip"):
                with zipfile.ZipFile(input_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)
                filepaths = collect_cpp_files(tmpdir, extensions=(".cpp", ".h"))
            else:
                if not input_path.endswith((".cpp", ".h")):
                    st.error(
                        "Only .cpp or .h files are supported. Please upload a valid file."
                    )
                    return
                filepaths = [input_path]

            if not filepaths:
                st.error("No C++ files found.")
                return

            clang_args = clang_args_input.strip().split() if clang_args_input else []
            st.info(f"Detected {len(filepaths)} file(s) for analysis")

            try:
                all_classes = []
                index = Index.create()

                for filepath in filepaths:
                    tu = index.parse(filepath, args=clang_args)
                    if tu:
                        classes = extract_classes(tu.cursor, base_dir=tmpdir)
                        all_classes.extend(classes)

                if show_json:
                    st.subheader("JSON Result")
                    st.download_button(
                        label="Download JSON Result",
                        data=json.dumps(all_classes, indent=2, ensure_ascii=False),
                        file_name="class_result.json",
                        mime="application/json",
                    )
                    st.json(all_classes)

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
