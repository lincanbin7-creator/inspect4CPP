# Meeting Minutes  
**Date:** June 25, 2025  
**Time:** 11:00–11:30  
**Format:** Microsoft Teams (Online)  
**Topic:** AST Parser Refactoring and CLI Enhancement  
**Attendees:**  
- Juan Rodriguez Herrera (Supervisor)  
- Canbin Lin (Student, S2666548)  

## Agenda
1. Refactoring of `ast_parser.py` for better libclang handling  
2. Extension of CLI features in `cli.py`  
3. Project dependencies update  

## Summary of Discussions

### 1. `ast_parser.py` Refactoring
- The `libclang` path resolution was improved to avoid hardcoding. The new detection order is:
  a. Check for `LIBCLANG_PATH` environment variable  
  b. Attempt auto-detection via `ctypes.util.find_library('clang')`  
  c. Fallback to OS-specific default paths  
- A new utility function `collect_cpp_files()` was introduced to support input flexibility:
  - Accepts either a single C++ file or a directory  
  - Supports recursive traversal and `.cpp` file filtering  
- The AST parser now includes:
  - Optional output redirection to a file  
  - Filtering for specific node types (e.g., functions only)  
  - Depth control for printed AST  

### 2. CLI Enhancements (`cli.py`)
- CLI now supports both file and directory input.
- New command-line options:
  - `--verbose` to show diagnostics (errors/warnings)  
  - `--show-ast` to display AST structure  
  - `--max-depth` to control AST output depth  
  - `--functions-only` to filter only function declarations  
  - `--output <file>` to redirect output to a file  
- Behavior dynamically adjusts for batch input, with summary statistics for multiple files.

### 3. `requirements.txt` Update
- Dependencies required for parsing and CLI functionality were explicitly added to ensure smooth installation using `pip` or relevant system package managers.

## Outcome
- Supervisor confirmed that the refactoring aligns with best practices and improves project portability.
- Further improvements and testing will continue based on this foundation.