# Utils Module

The **utils** module provides shared helper functions and classes used across the *inspect4C++* codebase.  
These utilities encapsulate common functionality to reduce duplication and simplify maintenance.

## Components

### `file_utils.py`
Provides file-handling and filesystem-related helpers, such as:
- Reading and writing files safely
- Creating and cleaning temporary directories
- Validating file paths and extensions

### `html_utils.py`
Contains helpers for generating or processing HTML content, including:
- Building HTML templates for reports
- Escaping and sanitising text for safe rendering
- Embedding analysis results into HTML layouts

### `report_utils.py`
Provides functions for assembling and formatting analysis reports, including:
- Combining results from multiple modules
- Structuring data for visualisation
- Preparing output for CLI and web views

## Usage

These utilities are designed to be imported where needed in the CLI, web UI, or analysis modules:

```python
from inspect4cpp.utils import file_utils, html_utils, report_utils

# Example: save a report
file_utils.save_file('results/report.txt', 'Analysis complete.')
