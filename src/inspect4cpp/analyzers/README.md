# Analyzers Module

The **analyzers** module provides a collection of tools for static analysis of C++ projects.  
It contains both AST-based and non-AST-based tools, each focused on extracting specific types of information from source code and related project files.

---

## AST-based Analysis

- **AST Parser (`ast_parser.py`)**  
  Parse the full abstract syntax tree (AST) of C++ source files, with optional filtering by node kind and depth.

- **Metadata Extractor (`metadata_extractor.py`)**  
  Extract global functions, structs, classes, member variables, constants, and enums via AST traversal.

- **Class Extractor (`class_extractor.py`)**  
  Identify class names, inheritance relationships, methods, and member variables.

- **Function Extractor (`function_extractor.py`)**  
  Retrieve metadata for non-main functions, including name, return type, parameters, and location.

- **Main Detector (`main_detector.py`)**  
  Locate `main()` or equivalent entry-point functions in the codebase.

- **Body Detector (`body_detector.py`)**  
  Extract user-defined function bodies and signatures, excluding declarations and `main()`.

- **Call Graph Extractor (`call_graph_extractor.py`)**  
  Generate a cross-file call graph showing internal and nested function calls.

- **Inline Comment Extractor (`inline_comment_extractor.py`)**  
  Parse inline documentation comments (e.g., `///`, `/** */`) and associate them with relevant declarations.

---

## Non-AST Metadata Analysis

- **Project Info Extractor (`project_info_extractor.py`)**  
  Gather high-level documentation such as README content, license text, and repository-level information.

- **Build Parser (`build_parser.py`)**  
  Analyse `CMakeLists.txt` and Makefiles to extract build targets, compiler flags, and project structure.

- **Dependencies Extractor (`dependencies_extractor.py`)**  
  Track and map `#include` directives to understand file-level dependencies.

- **Structure Tree Generator (`structure_tree.py`)**  
  Produce a hierarchical representation of the repository’s folders and file types.

- **Test Detector (`test_detector.py`)**  
  Identify and classify test-related files and frameworks (e.g., GoogleTest, Catch2, Boost.Test).

- **Software Type Detector (`software_type_detector.py`)**  
  Determine whether a project is a library, application, package, or script using static heuristics.

- **Doxygen Parser (`doxygen_parser.py`)**  
  Parse Doxygen-generated XML files to extract structured documentation for classes and functions.
