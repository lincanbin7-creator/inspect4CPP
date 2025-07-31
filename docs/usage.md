# inspect4C++

[![Project Status: Active – The project is in active development](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

<img src="images/inspect4cpp_icon.png" alt="inspect4C++ logo" width="200"/>

**inspect4C++** is a modular static analysis toolkit for C++ codebases.**
**It extracts structural and semantic insights from source code — including functions, classes, documentation, dependencies, and project structure— without requiring compilation.

> **Inspired by **[inspect4py](https://github.com/SoftwareUnderstanding/inspect4py), reimagined to address the complexity of modern C++ projects.

`inspect4C++` provides both a **command-line interface** and a **web-based UI** for running its analysis modules.

## Usage Guide

This guide provides step-by-step instructions for installing and using *inspect4C++* via both the command-line interface (CLI) and the web-based UI.

### Unified CLI Usage Guide

#### Basic Command

```bash
inspect4cpp <subcommand> [options]
```

#### Available Subcommands

| Subcommand       | Description                                                  |
| ---------------- | ------------------------------------------------------------ |
| `ast`            | Parse C++ source files and output structured AST             |
| `body`           | Analyze all non-main C/C++ function definitions and extract metadata |
| `build`          | Extract build system metadata from a C++ project (e.g., Makefile, CMake) |
| `call-graph`     | Extract function call graph from C++ source file(s)          |
| `class`          | Extract class metadata from C++ source file(s)               |
| `dependencies`   | Extract header and CMake dependency information              |
| `doxygen`        | Extract class and function documentation from Doxygen XML    |
| `function`       | Extract function metadata including docstrings, body, return type, etc. |
| `inline-comment` | Extract inline doc comments from C/C++ source file(s)        |
| `main`           | Detect `main()` in C/C++ file(s) or directory and extract features |
| `metadata`       | Extract high-level structural metadata such as classes, functions, etc. |
| `project-info`   | Extract project-level metadata (README, license, GitHub stars) |
| `software-type`  | Classify a repository as executable, library, header-only, or mixed |
| `structure-tree` | Generate a directory structure tree from a C/C++ project     |
| `test`           | Detect C/C++ test files and infer test frameworks            |

#### Output Options (Required for Most Subcommands)

```bash
--output-json      # Generate JSON output (required for HTML output)
--output-html      # Generate HTML output (requires --output-json)
--pretty           # Print formatted JSON to console (optional)
--out-dir PATH     # Output directory for files (default: outputs)
```

> You must include at least one output flag (`--output-json`, `--output-html`, or `--pretty`) for most modules to produce results.

#### Example: Run Function and Class Extractors

```bash
python -m inspect4cpp function src/ --output-json --output-html
python -m inspect4cpp class src/ --output-json --out-dir results/
```

------
### Module-Specific CLI Usage Guide
#### `ast_parser_cli.py` Usage Guide

`ast_parser_cli.py` is a command-line utility designed to extract structured Abstract Syntax Tree (AST) data from C++ source files using `libclang`. It is part of the *inspect4C++* toolkit.

##### Key Features

- Parse individual C++ files or entire directories.
- Accept custom Clang compilation arguments (e.g., `-std=c++17`, `-Iinclude`).
- Filter AST nodes by kind, such as `function`, `class`, `struct`, `var`.
- Limit the maximum depth of the AST.
- Multiple output formats:
  - **Console**: Output JSON to stdout, either prettified or compact.
  - **JSON**: Save structured AST data to a JSON file.
  - **HTML**: Generate an HTML report based on the JSON output.

##### Usage

```bash
inspect4cpp ast [path] [options]
```

##### Options

| Option           | Description                                                  |
| ---------------- | ------------------------------------------------------------ |
| `--compile-args` | Compilation arguments passed to Clang (as a string).         |
| `--filter`       | Restrict output to specified AST node kinds (e.g., `function`, `class`). |
| `--max-depth`    | Set maximum tree depth for AST traversal.                    |
| `--output-json`  | Output the parsed AST as a JSON file.                        |
| `--output-html`  | Generate a browsable HTML report.                            |
| `--pretty`       | Prettify JSON output to the console.                         |
| `--out-dir`       | Specify the output directory for JSON or HTML reports.       |
| `-h`, `--help`   | Display help message and exit.                               |

##### Supported Input

- Single `.cpp` or `.h` file
- Directory containing C++ source code

##### Examples

```bash
# Parse a single file and pretty-print to terminal
inspect4cpp ast example.cpp --pretty

# Parse a directory and generate both JSON and HTML outputs
inspect4cpp ast test/ --output-json --output-html

# Apply a filter to include only functions and classes
inspect4cpp ast test/ --filter function class

# Save outputs to a specific directory
inspect4cpp ast src/ --output-json --output-html --out-dir results/
```

---
#### `metadata_extractor_cli.py` Usage Guide

`metadata_extractor_cli.py` is a command-line utility for extracting structured metadata from C++ source files using `libclang`. It identifies functions, classes, structs, enums, and global variables from one or more source files.

##### Usage

```bash
inspect4cpp metadata [path] [options]
```

##### Options

| Option          | Description                                                         |
| --------------- | ------------------------------------------------------------------- |
| `--clang-arg`   | Additional Clang compile arguments (repeatable, e.g., `-Iinclude`). |
| `--output-json` | Save the parsed metadata as a JSON file.                            |
| `--output-html` | Generate an HTML report.                                            |
| `--pretty`      | Prettify JSON output for console display or file.                   |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports.          |
| `-h`, `--help`  | Display help message and exit.                                      |

##### Supported Input

* Single `.cpp`, `.cc`, `.cxx`, or `.c++` file
* Directory containing C/C++ implementation files

##### Examples

```bash
# Pretty-print metadata for a single file
inspect4cpp metadata file.cpp --pretty

# Analyse a directory and save JSON/HTML to default output directory
inspect4cpp metadata test/ --output-json --output-html

# Save to a custom output directory
inspect4cpp metadata test/ --output-json --output-html --out-dir reports

# Add custom Clang include path and language standard
inspect4cpp metadata test/ --clang-arg="-Iinclude" --clang-arg="-std=c++20"
```

---

#### `class_extractor_cli.py` Usage Guide

`class_extractor_cli.py` is a command-line utility for extracting class metadata from C++ source files using `libclang`. It identifies top-level class definitions, methods, member variables, and inheritance across one or more source files.

##### Usage

```bash
inspect4cpp class [path] [options]
```

##### Options

| Option          | Description                                                         |
| --------------- | ------------------------------------------------------------------- |
| `--clang-arg`   | Additional Clang compile arguments (repeatable, e.g., `-Iinclude`). |
| `--output-json` | Save the parsed class metadata as a JSON file.                      |
| `--output-html` | Generate an HTML report.                                            |
| `--pretty`      | Prettify JSON output for console display or file.                   |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports.          |
| `-h`, `--help`  | Display help message and exit.                                      |

##### Supported Input

* Single `.cpp`, `.cc`, `.cxx`, or `.c++` file
* Directory containing C/C++ implementation files

##### Examples

```bash
# Pretty-print class metadata for a single file
inspect4cpp class file.cpp --pretty

# Analyse a directory and save JSON/HTML to default output directory
inspect4cpp class test/ --output-json --output-html

# Print metadata to console from a directory
inspect4cpp class test/ --pretty

# Save outputs to a custom folder
inspect4cpp class test/ --output-json --output-html --out-dir reports

# Add custom Clang flags for parsing
inspect4cpp class test/ --clang-arg="-std=c++20" --clang-arg="-Iinclude"
```

---

#### `function_extractor_cli.py` Usage Guide

`function_extractor_cli.py` is a command-line utility for extracting function metadata from C++ source files using `libclang`. It captures function names, signatures, return types, modifiers, call expressions, and class/method context.

##### Usage

```bash
inspect4cpp function [path] [options]
```

##### Options

| Option          | Description                                                         |
| --------------- | ------------------------------------------------------------------- |
| `--clang-arg`   | Additional Clang compile arguments (repeatable, e.g., `-Iinclude`). |
| `--output-json` | Save the parsed function metadata as a JSON file.                   |
| `--output-html` | Generate an HTML report.                                            |
| `--pretty`      | Prettify JSON output for console display or file.                   |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports.          |
| `-h`, `--help`  | Display help message and exit.                                      |

##### Supported Input

* Single `.cpp`, `.cc`, `.cxx`, or `.c++` file
* Directory containing C/C++ implementation files

##### Examples

```bash
# Pretty-print function metadata for a single file
inspect4cpp function file.cpp --pretty

# Analyse a directory and save JSON/HTML to default output directory
inspect4cpp function test/ --output-json --output-html

# Save to a custom folder
inspect4cpp function test/ --output-json --output-html --out-dir reports

# Add custom Clang flags for parsing
inspect4cpp function test/ --clang-arg="-std=c++20" --clang-arg="-Iinclude"
```

---

#### `main_detector_cli.py` Usage Guide

`main_detector_cli.py` is a command-line utility for detecting `main()` function definitions in C/C++ source files. It captures locations, signatures (e.g. `argc`, `argv`), return types, and other metadata.

##### Usage

```bash
inspect4cpp main [path] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the parsed metadata as a JSON file.                   |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* Single `.cpp`, `.cc`, `.cxx`, or `.c++` file
* Directory containing C/C++ source files

##### Examples

```bash
# Pretty-print results to console
inspect4cpp main test/ --pretty

# Save JSON and HTML to default output directory
inspect4cpp main test/ --output-json --output-html

# Analyse a single file and output to a custom folder
inspect4cpp main example.cpp --output-json --output-html --out-dir results
```

---

#### `body_detector_cli.py` Usage Guide

`body_detector_cli.py` is a command-line utility for extracting metadata from C/C++ function bodies using `libclang`. It identifies all non-`main()` function definitions and captures detailed information for each.

##### Usage

```bash
inspect4cpp body [path] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the parsed metadata as a JSON file.                   |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display.                  |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* Single `.cpp` or `.h` file
* Directory containing C/C++ source files

##### Examples

```bash
# Analyse a directory and pretty-print JSON to the terminal
inspect4cpp body test/ --pretty

# Save both JSON and HTML reports to the default output directory
inspect4cpp body test/ --output-json --output-html

# Specify a custom output directory
inspect4cpp body test/ --output-json --output-html --out-dir results/

# Analyse a single file and output pretty JSON
inspect4cpp body example.cpp --pretty
```

---

#### `call_graph_extractor_cli.py` Usage Guide

`call_graph_extractor_cli.py` is a command-line utility for extracting function call graphs from C++ source files using `libclang`. It maps caller-callee relationships across functions in a file or directory.

##### Usage

```bash
inspect4cpp call-graph [path] [options]
```

##### Options

| Option          | Description                                                         |
| --------------- | ------------------------------------------------------------------- |
| `--clang-arg`   | Additional Clang compile arguments (repeatable, e.g., `-Iinclude`). |
| `--output-json` | Save the extracted call graph as a JSON file.                       |
| `--output-html` | Generate an HTML report.                                            |
| `--pretty`      | Prettify JSON output for console display or file.                   |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports.          |
| `-h`, `--help`  | Display help message and exit.                                      |

##### Supported Input

* Single `.cpp`, `.cc`, `.cxx`, or `.c++` file
* Directory containing C/C++ implementation files

##### Examples

```bash
# Pretty-print call graph for a single file
inspect4cpp call-graph file.cpp --pretty

# Analyse a directory and save JSON/HTML to default output directory
inspect4cpp call-graph test/ --output-json --output-html

# Print results to console from a directory
inspect4cpp call-graph test/ --pretty

# Save outputs to a custom folder
inspect4cpp call-graph test/ --output-json --output-html --out-dir reports

# Add Clang flags for parsing
inspect4cpp call-graph test/ --clang-arg="-std=c++20" --clang-arg="-Iinclude"
```

---

#### `inline_comment_extractor_cli.py` Usage Guide

`inline_comment_extractor_cli.py` is a command-line utility for extracting inline documentation comments from C/C++ source files using `libclang`. It collects raw documentation comments (e.g., `///`, `/** */`) attached to declarations such as classes, structs, and functions.

##### Usage

```bash
inspect4cpp inline-comment [path] [options]
```

##### Options

| Option          | Description                                                         |
| --------------- | ------------------------------------------------------------------- |
| `--clang-arg`   | Additional Clang compile arguments (repeatable, e.g., `-Iinclude`). |
| `--output-json` | Save the extracted comments as a JSON file.                         |
| `--output-html` | Generate an HTML report.                                            |
| `--pretty`      | Prettify JSON output for console display or file.                   |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports.          |
| `-h`, `--help`  | Display help message and exit.                                      |

##### Supported Input

* Single `.cpp`, `.c`, `.cc`, `.cxx`, `.c++`, `.h`, or `.hpp` file
* Directory containing C/C++ source and header files

##### Examples

```bash
# Pretty-print inline comments for a single file
inspect4cpp inline-comment file.cpp --pretty

# Analyse a directory and save JSON/HTML to default output directory
inspect4cpp inline-comment test/ --output-json --output-html

# Save results to a custom folder
inspect4cpp inline-comment test/ --output-json --output-html --out-dir reports

# Provide Clang flags for parsing
inspect4cpp inline-comment test/ --clang-arg="-Iinclude" --clang-arg="-std=c++20"
```

---
#### `project_info_extractor_cli.py` Usage Guide

`project_info_extractor_cli.py` is a command-line utility for extracting high-level metadata from a local project directory or a GitHub repository. It supports retrieving README content, license information, and star counts (for GitHub sources).

##### Usage

```bash
inspect4cpp project-info [path_or_url] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the extracted project metadata as a JSON file.        |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* Local project directory path
* GitHub repository URL

##### Examples

```bash
# Pretty-print project info for a local directory
inspect4cpp project-info ./myproject --pretty

# Extract info from GitHub and save JSON/HTML to default output folder
inspect4cpp project-info https://github.com/user/repo --output-json --output-html

# Output to a custom reports folder
inspect4cpp project-info ./myproject --output-json --output-html --out-dir reports
```

---
#### `build_parse_cli.py` Usage Guide

`build_parse_cli.py` is a command-line utility for extracting build system metadata from a C++ project directory. It scans recursively for subprojects that contain `CMakeLists.txt` or `Makefile` files and aggregates their build metadata.

##### Usage

```bash
inspect4cpp build [project_dir] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the aggregated build metadata as a JSON file.         |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* A directory containing CMake or Makefile-based C++ projects

##### Examples

```bash
# Pretty-print all discovered build metadata to the console
inspect4cpp build myproject/ --pretty

# Save results as JSON and HTML to the default output directory
inspect4cpp build myproject/ --output-json --output-html

# Save to a custom reports directory
inspect4cpp build myproject/ --output-json --output-html --out-dir reports
```

---

#### `dependencies_extractor_cli.py` Usage Guide

`dependencies_extractor_cli.py` is a command-line utility for extracting header and build system dependencies from C++ projects. It detects `#include` statements and build system usage from both `CMakeLists.txt` and `Makefile` files (e.g. `find_package`, `target_link_libraries`, or library references in Makefiles).

##### Usage

```bash
inspect4cpp ddependencies [path] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the extracted dependency data as a JSON file.         |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* Project directory with `CMakeLists.txt` and/or `Makefile`
* A single `CMakeLists.txt` or `Makefile` file

##### Examples

```bash
# Pretty-print dependencies to the console
inspect4cpp dependencies ./myproject --pretty

# Save JSON and HTML to the default output directory
inspect4cpp dependencies ./myproject --output-json --output-html

# Analyse a specific file (e.g., CMakeLists.txt or Makefile)
inspect4cpp dependencies ./myproject/Makefile --output-json

# Save results to a custom output directory
inspect4cpp dependencies ./myproject --output-json --output-html --out-dir reports
```

---
#### `structure_tree_cli.py` Usage Guide

`structure_tree_cli.py` is a command-line utility for generating a visual tree structure of a C/C++ project's file layout. It supports filtering by common C/C++ file extensions and optionally includes hidden files or directories.

##### Usage

```bash
inspect4cpp structure-tree [directory] [options]
```

##### Options

| Option             | Description                                                |
| ------------------ | ---------------------------------------------------------- |
| `--output-json`    | Save the structure as a JSON file.                         |
| `--output-html`    | Generate an HTML report from the JSON output.              |
| `--pretty`         | Prettify JSON output for console display or file.          |
| `--include-hidden` | Include hidden files and folders in the structure output.  |
| `--out-dir`        | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`     | Display help message and exit.                             |

##### Supported Input

* A directory containing C/C++ source and header files

##### Examples

```bash
# Print the structure tree to the console
inspect4cpp structure-tree ./project --pretty

# Save JSON and HTML to the default output directory
inspect4cpp structure-tree ./project --output-json --output-html

# Include hidden files and folders in the output
inspect4cpp structure-tree ./project --include-hidden --pretty

# Save output to a custom reports directory
inspect4cpp structure-tree ./project --output-json --output-html --out-dir results
```

---
#### `test_detector_cli.py` Usage Guide

`test_detector_cli.py` is a command-line utility for detecting C/C++ test files and identifying their associated test frameworks (e.g. GoogleTest, Catch2). It scans project directories or individual files and reports framework usage and test macros.

##### Usage

```bash
inspect4cpp test [path] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the test detection results as a JSON file.            |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* Directory containing C/C++ test files
* A single `.cpp` or `.cc` file containing tests

##### Examples

```bash
# Pretty-print detected test information to the console
inspect4cpp test ./test --pretty

# Save test detection output to default directory
inspect4cpp test ./test --output-json --output-html

# Analyse a specific test file
inspect4cpp test ./test/case_test.cpp --output-json --output-html

# Save output to a custom folder
inspect4cpp test ./test --output-json --output-html --out-dir results
```

---
#### `software_type_detector_cli.py` Usage Guide

`software_type_detector_cli.py` is a command-line utility for classifying the type of software in a given project directory. It categorises the project as a **library**, **application**, **package**, **script**, or **unknown**, based on project structure and common indicators.

##### Usage

```bash
inspect4cpp software-type [path] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the classification result as a JSON file.             |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* A project root directory (local filesystem)

##### Examples

```bash
# Print software type classification to console
inspect4cpp software-type /my/project --pretty

# Save classification as JSON and HTML to the default output directory
inspect4cpp software-type /my/project --output-json --output-html

# Output results to a custom folder
inspect4cpp software-type /my/project --output-json --output-html --out-dir results
```

---
#### `doxygen_parser_cli.py` Usage Guide

`doxygen_parser_cli.py` is a command-line utility for extracting structured documentation from a Doxygen-generated XML output directory. It gathers information on functions, classes, and modules, and outputs it in JSON or HTML format.

##### Usage

```bash
inspect4cpp doxygen [doxygen_xml_dir] [options]
```

##### Options

| Option          | Description                                                |
| --------------- | ---------------------------------------------------------- |
| `--output-json` | Save the parsed documentation as a JSON file.              |
| `--output-html` | Generate an HTML report.                                   |
| `--pretty`      | Prettify JSON output for console display or file.          |
| `--out-dir`     | Specify the output directory for JSON and/or HTML reports. |
| `-h`, `--help`  | Display help message and exit.                             |

##### Supported Input

* A directory containing Doxygen XML output (e.g., `build/xml`)

##### Examples

```bash
# Pretty-print structured documentation to the console
inspect4cpp doxygen build/xml --pretty

# Save documentation as JSON and HTML to the default output directory
inspect4cpp doxygen build/xml --output-json --output-html

# Output files to a custom folder
inspect4cpp doxygen build/xml --output-json --output-html --out-dir reports
```

------

### Web Interface Usage Guide

To use the web UI:

```bash
streamlit run src/inspect4cpp/web/home.py
```

Then open `http://localhost:8501` in your browser.

#### Web Interface Pages

The web UI is structured as follows:

- **Overview Page**  
  Provides a high-level summary of all available analysis modules, including their purpose, typical use cases, and output formats.

- **Analysis Module Pages**  
  Each module has its own dedicated page featuring:
  - A brief description of what the module does  
  - Input/output expectations  
  - A usage guide  
  - If available, visualised reports (from JSON/HTML outputs)

> This makes it easier for users to browse documentation and results side-by-side without switching between CLI and code.

#### Output Files

Each module can produce:

- `.json`: structured machine-readable output
- `.html`: human-readable visual report