# Test Directory

This directory contains the automated test suite for *inspect4C++*, used to validate the functionality of each core module. It includes Python-based unit tests and corresponding test data/fixtures for each component of the system.

## Structure Overview

* **Individual Test Files**: Each `test_*.py` file contains unit tests for a specific *inspect4C++* module or feature.
* **`test_files/`**: Contains subdirectories with module-specific test data, fixtures, and example source files.

## Main Files

* `test_ast_parser.py` – Unit tests for the AST parser.
* `test_body_detector.py` – Tests for code body detection.
* `test_build_parser.py` – Tests for the build parser.
* `test_call_graph_extractor.py` – Tests for call graph extraction.
* `test_class_extractor.py` – Tests for class extraction.
* `test_dependencies_extractor.py` – Tests for dependency extraction.
* `test_doxygen_parser.py` – Tests for parsing Doxygen XML output.
* `test_function_extractor.py` – Tests for function detection and extraction.
* `test_inline_comment_extractor.py` – Tests for inline comment extraction.
* `test_main_detector.py` – Tests for `main` function detection.
* `test_metadata_extractor.py` – Tests for metadata extraction.
* `test_project_info_extractor.py` – Tests for project information extraction.
* `test_software_type_detector.py` – Tests for software type detection.
* `test_structure_tree.py` – Tests for structure tree generation.
* `test_test_detector.py` – Tests for detecting other tests in the project.

## `test_files/` Subdirectory

This folder mirrors the main test files and contains all input data, such as:

* C++ source files
* XML/JSON fixtures
* Specialised header or source examples

Each subfolder in `test_files/` corresponds to a test module name, holding only the data relevant to that module.

## Running Tests

From the repository root, run:

```bash
pytest tests/
```

Or run a specific test:

```bash
pytest tests/test_ast_parser.py
```

## Notes

* Keep all fixtures in `test_files/` synchronised with their related test scripts.
* Maintain test modularity: each `test_*.py` should cover only one module’s functionality.
