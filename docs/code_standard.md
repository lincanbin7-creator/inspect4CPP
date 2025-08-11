# inspect4C++

[![Project Status: Active – The project is in active development](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

<img src="images/inspect4cpp_icon.png" alt="inspect4C++ logo" width="200"/>

**inspect4C++** is a modular static analysis toolkit for C++ codebases.**
**It extracts structural and semantic insights from source code — including functions, classes, documentation, dependencies, and project structure— without requiring compilation.

> **Inspired by **[inspect4py](https://github.com/SoftwareUnderstanding/inspect4py), reimagined to address the complexity of modern C++ projects.

`inspect4C++` provides both a **command-line interface** and a **web-based UI** for running its analysis modules.

## Code Standard

This document defines the coding standards for *inspect4C++*. It is designed to ensure consistency, maintainability, and clarity across all modules.

### Import Style

Organise imports in this order, with a blank line between groups:

```python
# Standard libraries
import os

# Third-party libraries
import clang.cindex
import pandas as pd

# Local application modules
from core.ast_parser import parse_cpp_file
from extractors.function_extractor import extract_functions
```

------

### Naming Conventions

| Element   | Style                       | Example               |
| --------- | --------------------------- | --------------------- |
| Variable  | `snake_case`                | `file_cache`          |
| Function  | `snake_case`                | `extract_functions()` |
| Class     | `PascalCase`                | `FunctionExtractor`   |
| Constant  | `UPPER_CASE`                | `DEFAULT_CLANG_ARGS`  |
| Filename  | `lowercase_with_underscore` | `body_detector.py`    |
| Directory | lowercase                   | `core`, `extractors`  |

------

### Functions & Classes

- Use **type hints** and **Google-style docstrings**.
- Keep functions ≤ 50 lines; split longer logic.
- Avoid mutable default parameters.
- Public APIs must document parameters, return values, and exceptions.

Example:

```python
def extract_functions(filepath: str, max_depth: int = 5) -> list[dict]:
    """Extract function definitions from a C++ source file.

    Args:
        filepath: Path to the C++ source file.
        max_depth: Maximum AST traversal depth.

    Returns:
        A list of dictionaries containing function metadata.
    """
```

------

### Coding Practices

- Avoid magic values; define in a configuration module.
- Use early returns to reduce nesting.
- Use comprehensions where appropriate.
- Always use `"utf-8"` encoding for file I/O.

------

### Logging & Debugging

- Use `logging.getLogger(__name__)`, not `print()`.
- Log levels:
  - `DEBUG`: Detailed internal states
  - `INFO`: General operations
  - `WARNING`: Recoverable issues
  - `ERROR`: Critical failures

------

### Code Style Enforcement

- Use **Black** (version pinned in pre-commit configuration).
- Use **Flake8** for linting.

------

### Testing & Quality Assurance

inspect4C++ employs multiple layers of testing beyond standard unit testing to ensure quality and correctness:

- **Unit Tests**: For isolated modules.
- **Integration Tests**: Validate interoperability between components such as parsers and extractors.
- **Functional Tests**: Ensure that the end-to-end analysis pipeline behaves as expected.
- **Performance Tests**: Monitor execution time and memory use on representative datasets.
- **Regression Tests**: Detect and prevent the reintroduction of previously resolved bugs or issues.