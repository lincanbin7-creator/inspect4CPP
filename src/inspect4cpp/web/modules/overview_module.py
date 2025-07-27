"""
overview_module.py

This module defines the landing page (overview) for the inspect4C++ Streamlit application.

It introduces the purpose and capabilities of the tool, provides usage instructions,
and categorises all analysis modules into AST-based and non-AST-based groups.

Displayed sections:
- Project title and logo
- Introductory paragraph with external reference
- Step-by-step usage guide
- Categorised module descriptions
- Footer with link to the GitLab source repository

This module is intended to be rendered via the `render_overview_module()` function.
"""

import streamlit as st
from PIL import Image


def render_overview_module():
    """
    Render the overview page for inspect4C++.

    This function defines the landing page for the web-based static analysis platform
    `inspect4C++`, using Streamlit to display an overview of the tool’s purpose, usage
    instructions, and a categorised list of available analysis modules.

    Features displayed:
    - Project title and description
    - Introductory explanation of the tool and its output
    - Categorised breakdown of AST-based and non-AST-based modules
    - Link to the project's source code repository (GitLab)

    The content is fully formatted using HTML and Streamlit Markdown components.
    """

    # ----------------------------------------------------------------------
    # Title: inspect4C++ header
    # ----------------------------------------------------------------------
    st.markdown(
        "<h1 style='text-align: center; font-style: italic; font-weight: bold;'>inspect4C++</h1>",
        unsafe_allow_html=True,
    )

    # ----------------------------------------------------------------------
    # Introduction block
    # ----------------------------------------------------------------------
    st.markdown(
        """
    <div style='text-align: center; font-size: 1.05rem; line-height: 1.6;'>
        <b><i>inspect4C++</i></b> is a static analysis tool developed for C++ codebases,<br>
        inspired by the open-source project
        <a href="https://github.com/SoftwareUnderstanding/inspect4py" target="_blank"><b><i>inspect4py</i></b></a>.<br><br>
        It performs static analysis directly on source code to extract a wide range of metadata — including<br>
        <i>functions</i>, <i>classes</i>, <i>documentation comments</i>, <i>control flow</i>, and <i>dependencies</i> —<br>
        and presents the results in structured <code>JSON</code> and <code>HTML</code> formats.
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ----------------------------------------------------------------------
    # How to use
    # ----------------------------------------------------------------------
    st.subheader("How to use inspect4C++")
    st.markdown(
        """
    All features are available via the sidebar and are grouped into two categories:

    - **AST-based Analysis**: Modules that operate on the abstract syntax tree
    - **Non-AST Metadata Analysis**: Modules that examine project structure, build configurations, and test logic

    Select any module from the sidebar to begin analysing your C++ codebase.

    <b><i>inspect4C++</i></b> operates directly on source files — no compilation or execution is required.
    """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ----------------------------------------------------------------------
    # Module Categories
    # ----------------------------------------------------------------------
    st.markdown("<h3>Module categories</h3>", unsafe_allow_html=True)

    # AST-based modules
    st.markdown("**AST-based Analysis**")
    st.markdown(
        """
    - **AST Parser**: Visualise the full abstract syntax tree of C++ source files with optional filtering by node kind and depth
    - **Metadata Extractor**: Extract global functions, structs, classes, member variables, constants and enums via AST
    - **Class Extractor**: Identify class names, inheritance structure, methods, and member variables
    - **Function Extractor**: Extract metadata of non-main functions including name, return type, parameters, and location
    - **Main Function Detector**: Locate `main()` or equivalent entry-point functions in the codebase
    - **Body Detector**: Retrieve user-defined function bodies and signatures, excluding declarations and `main()`
    - **Call Graph Extractor**: Generate a cross-file call graph visualising internal and nested function calls
    - **Inline Comment Extractor**: Parse inline documentation (e.g., `///`, `/** */`) and link it to relevant declarations
    """
    )

    # Non-AST modules
    st.markdown("**Non-AST Metadata Analysis**")
    st.markdown(
        """
    - **Project Info Extractor**: Extract high-level documentation such as README content, license text, and GitHub stars from a C++ project archive or repository
    - **Build Parser**: Analyse CMakeLists.txt and Makefiles to extract build targets, flags, and project structure
    - **Dependencies Extractor**: Track and map `#include` directives to understand file-level dependencies
    - **Structure Tree Generator**: Generate a hierarchical view of the repository's folders and file types
    - **Test Detector**: Identify and classify test-related files and frameworks such as GoogleTest, Catch2, or Boost.Test
    - **Software Type Detector**: Infer whether the project is a library, application, package, or script using static heuristics
    - **Doxygen Parser**: Parse Doxygen-generated XML files to extract structured documentation for classes and functions
    """
    )

    st.markdown("---")

    # ----------------------------------------------------------------------
    # Footer: GitLab repo link
    # ----------------------------------------------------------------------
    st.markdown(
        """
    <div style='text-align: center; font-size: 0.95rem;'>
        Project source code:
        <a href="https://git.ecdf.ed.ac.uk/msc-24-25/s2666548" target="_blank">GitLab Repository</a>
    </div>
    """,
        unsafe_allow_html=True,
    )
