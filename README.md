# Inspect4C++: A Knowledge Extraction and Static Analysis Framework for C++

**Student**: Canbin Lin (s2666548@ed.ac.uk)  
**EPCC Supervisor**: Dr. Juan Rodriguez Herrera (j.herrera@epcc.ed.ac.uk, EPCC, The University of Edinburgh)

---

## Project Overview
**inspect4C++** is a static analysis tool designed for C/C++ repositories, inspired by the successful **inspect4py** project in the Python ecosystem.  
Through static code analysis (SCA), it extracts various types of metadata from C/C++ source code—such as functions, classes, documentation comments, control flow, and dependencies—and outputs these in structured JSON format, enabling further visualization or integration with other tools.

> **Keywords**: Static Code Analysis, Software Repository Analysis, C/C++, Python, Knowledge Extraction, Abstract Syntax Trees (ASTs), Call Graphs

## Background
**inspect4py** is a static analysis tool that gathers rich metadata (e.g., functions, classes, documentation, control flow, dependencies) from Python code, outputting the results in JSON. This project aims to bring equivalent functionality to C/C++ (or Java) repositories, assisting developers in quickly obtaining insights into software structure and dependencies, thus simplifying code review and maintenance.

## Features and Goals
- **AST Generation**  
  Utilize Clang (or other suitable libraries) to parse C/C++ code into an Abstract Syntax Tree (AST), revealing in-depth syntax structures such as functions, classes, and macros.
- **Function and Class Metadata Extraction**  
  - Extract function names, parameters, return values, nesting, documentation comments, etc.  
  - Extract class names, inheritance relationships, member functions, documentation comments, etc.
- **Dependency and Requirements Extraction**  
  - Analyze Makefile/CMakeLists.txt to identify external libraries, including version information.  
  - Distinguish internal dependencies (files within the repository) from external dependencies (third-party libraries).
- **Call Graph and Directory Tree**  
  - Generate a function call list to show how different functions interact.  
  - Extract the project’s directory structure for better understanding of code organization.
- **Documentation and Main Function Detection**  
  - Extract Doxygen comments to retrieve and process function/class documentation.  
  - Detect `main` functions in the repository for quick identification of executable entry points.
- **Other Metadata Extraction**  
  - Read and extract README, License information.  
  - (Optionally) gather star counts if available, for repository popularity insights.
- **Output Format**  
  - Consolidate all extracted data into a unified JSON file to ensure compatibility with existing analysis/visualization workflows.

## Main Scripts of Feasibility Study
- **clang-experiment.py**  
  - Purpose: Parse C++ source code and generate AST output in text format (e.g., `ast_output.txt`).
- **call_graph.py**  
  - Purpose: Build a function call graph and produce both a visualization (`call_graph.png`) and JSON data (`call_graph.json`).
- **dependency_extractor.py**  
  - Purpose: Extract dependencies from C/C++ source code and CMakeLists.txt, saving results to `dependencies_output.txt`.
- **jason_dependencies_extractor.py**  
  - Purpose: Extends dependency extraction by also analyzing function and class definitions. Outputs detailed JSON (`dependencies_output.json`) suitable for integration with other tools.
- **jason_clang_experiment.py**  
  - Purpose: Similar to `clang-experiment.py` but specifically outputs JSON-format AST data for further processing and analysis.

## Installation and Usage

1. **Install LLVM/Clang**  
   - On macOS, you can install via Homebrew:
     ```bash
     brew install llvm
     ```
   - Ensure the path to `libclang` matches the path configured in the scripts.

2. **Install Python Dependencies**  
   - Use pip to install the required libraries:
     ```bash
     pip install -r requirements.txt
     ```

3. **Examples**  
   - Generate AST (text output):
     ```bash
     python clang-experiment.py <cpp_file>
     ```
   - Generate AST (JSON output):
     ```bash
     python json_clang_experiment.py <cpp_file>
     ```
   - Generate function call graph:
     ```bash
     python call_graph.py <cpp_file>
     ```
   - Extract dependencies:
     ```bash
     python dependency_extractor.py <source_file> <CMakeLists.txt>
     ```
   - Extended extraction (dependencies, functions, classes, etc. in JSON):
     ```bash
     python json_dependencies_extractor.py <source_file> <CMakeLists.txt>
     ```

## Project Outputs
- **JSON Output**  
  - **json_clang_experiment.py**: Produces JSON AST data.  
  - **json_dependencies_extractor.py**: Produces JSON with dependencies, functions, classes, etc.
- **Text and Image Output**  
  - **clang-experiment.py**: Outputs `ast_output.txt` (or similar).  
  - **call_graph.py**: Produces `call_graph.json` and a visualization image `call_graph.png`.  
  - **dependency_extractor.py**: Outputs dependency information to `dependencies_output.txt`.

## Acknowledgments
Special thanks to my advisor **Juan Rodriguez Herrera** (j.herrera@epcc.ed.ac.uk, EPCC, The University of Edinburgh) for the valuable guidance and support throughout this project.