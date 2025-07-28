# inspect4C++

[![Project Status: Active – The project is in active development](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

<img src="images/inspect4cpp_icon.png" alt="inspect4C++ logo" width="200"/>

**inspect4C++** is a modular static analysis toolkit for C++ codebases.  
It extracts structural and semantic insights from source code — including functions, classes, documentation, dependencies, and control flow — without requiring compilation.

> Inspired by [inspect4py](https://github.com/SoftwareUnderstanding/inspect4py), reimagined to address the complexity of modern C++ projects.

`inspect4C++` provides both a **command-line interface** and a **web-based UI** for running its analysis modules.

## Features

Modules are organised into two categories based on whether they operate on the abstract syntax tree (AST) or not.

### AST-based Modules

- **AST Parser** – Visualise the abstract syntax tree of source files  
- **Metadata Extractor** – Extract global functions, structs, enums, and constants  
- **Class Extractor** – Analyse class structures, inheritance, and members  
- **Function Extractor** – Identify non-main functions and extract their signatures  
- **Main Function Detector** – Locate the `main()` function or equivalent entry point  
- **Body Detector** – Extract function bodies excluding `main()`  
- **Call Graph Extractor** – Build and visualise function-level call graphs  
- **Inline Comment Extractor** – Associate inline comments with related code elements  

### Non-AST Modules

- **Project Info Extractor** – Extract documentation such as README content, licence text, and authorship  
- **Build Parser** – Analyse CMakeLists.txt or Makefiles to extract build targets and flags  
- **Dependencies Extractor** – Trace and map `#include` dependencies within and across files  
- **Structure Tree Generator** – Generate a hierarchical view of the project directory  
- **Test Detector** – Identify test-related files and frameworks (e.g., GoogleTest, Catch2)  
- **Software Type Detector** – Classify the project as a library, application, package, or script  
- **Doxygen Parser** – Parse Doxygen-generated XML to extract structured documentation  

## Source Code

Project repository:

> [GitLab – inspect4C++](https://git.ecdf.ed.ac.uk/msc-24-25/s2666548)

## Limitations

!!! warning
    `inspect4C++` currently supports **C++ projects only**.  
    Some features, such as the AST Parser, require external tools (e.g., `clang`).