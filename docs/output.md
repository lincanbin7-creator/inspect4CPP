# inspect4C++

[![Project Status: Active – The project is in active development](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

<img src="images/inspect4cpp_icon.png" alt="inspect4C++ logo" width="200"/>

**inspect4C++** is a modular static analysis toolkit for C++ codebases.**
**It extracts structural and semantic insights from source code — including functions, classes, documentation, dependencies, and project structure— without requiring compilation.

> **Inspired by **[inspect4py](https://github.com/SoftwareUnderstanding/inspect4py), reimagined to address the complexity of modern C++ projects.

`inspect4C++` provides both a **command-line interface** and a **web-based UI** for running its analysis modules.

## Output Format Documentation

**This document describes the output formats of various static analysis tools included in ***inspect4C++*. These tools extract structural, semantic, and documentation metadata to help understand and reason about codebases. The extracted data is formatted in both **JSON** and **HTML**, serving both machine consumption and human-readable documentation.

### Introduction

**This toolkit provides a suite of static code analysis modules tailored for C++ projects. Each module targets a specific aspect of code or project metadata, ranging from syntax trees and documentation to build configurations and dependency structures. The tools are designed to produce two parallel output formats:**

* **JSON**: The authoritative and structured format suitable for automated processing.
* **HTML**: A human-readable presentation layer generated from JSON using a `json-to-html` converter. This allows users to review outputs via a browser interface.

*(Note: All modules generate both JSON and HTML output, except AST Parser, which produces structured plain text `.txt` files.)*

**Both formats are UTF-8 encoded.**

---

### Output Formats

#### JSON Output

* **Purpose**: Machine-readable
* **Structure**: Schema-defined JSON objects or arrays
* **Usage**: Consumed by downstream tools, scripts, or APIs
* **File Extension**: `.json`

#### HTML Output

* **Purpose**: Human-readable
* **Structure**: Styled HTML tables and sections rendered from JSON data
* **Usage**: Viewed in browsers or embedded in web reports
* **Generation**: Derived using an external `json-to-html` utility
* **File Extension**: `.html`

**The HTML output is functionally equivalent to the JSON content but formatted for easier navigation and inspection by developers or reviewers.**

**Subsequent sections detail the schemas and examples for each module's output format.**

---

### AST-Based Analysis

**These modules rely on Clang’s AST (Abstract Syntax Tree) to perform precise and structured code analysis at the syntax and semantic level:**

#### AST Parser

**The Abstract Syntax Tree (AST) output is presented in a human-readable, indented text format that visually represents the syntactic structure of a C++ source file. Each line corresponds to a node in the AST and captures its type, identifier (if available), and source location.**

##### General Line Format

```
[<NODE_KIND>] <NODE_NAME> [<FILE_NAME>:<LINE_NUMBER>]
```

##### Components

* **`[NODE_KIND]`**  **
  **A required tag denoting the kind of AST node (as defined by Clang). Examples include:
  * `TRANSLATION_UNIT` – The top-level node representing a translation unit (i.e., a source file).
  * `FUNCTION_DECL` – A function declaration.
  * `PARM_DECL` – A function parameter.
  * `STRUCT_DECL` – A structure definition.
  * `VAR_DECL` – A variable declaration.
  * `CALL_EXPR` – A function call expression.
  * `COMPOUND_STMT` – A compound statement (block of code).
  * `IF_STMT`, `FOR_STMT`, `RETURN_STMT`, etc. – Control flow and other statement types.
  * `TYPE_REF`, `DECL_REF_EXPR`, `MEMBER_REF_EXPR`, `OVERLOADED_DECL_REF` – Expressions referring to declarations or types.
  * `UNEXPOSED_EXPR` – An expression node not directly exposed by Clang’s API.
* **`<NODE_NAME>`**  **
  **A descriptive label for the node. This is typically:
  * **The name of the function, variable, type, or referenced entity.**
  * `<anonymous>` if the node has no explicit identifier (e.g., unnamed compound statements or expressions).
* **`[FILE_NAME:LINE_NUMBER]`**  **
  **A location descriptor indicating the source file and line number where the node originates. This component is optional for synthetic or implicit nodes, but usually present.

##### Hierarchical Structure

* **The tree structure is represented via indentation:**
  * **Each level of nesting is indicated using two spaces per depth level.**
  * **Child nodes appear directly under their parent nodes with increased indentation.**
  * **This format mirrors the logical nesting of code (e.g., a function containing parameters and statements).**

##### Example Output

```
[TRANSLATION_UNIT] test.cpp
  [FUNCTION_DECL] my_function [test.cpp:10]
    [PARM_DECL] x [test.cpp:10]
    [PARM_DECL] y [test.cpp:10]
    [COMPOUND_STMT] <anonymous> [test.cpp:11]
      [IF_STMT] <anonymous> [test.cpp:12]
        [BINARY_OPERATOR] < [test.cpp:12]
          [DECL_REF_EXPR] x [test.cpp:12]
          [DECL_REF_EXPR] y [test.cpp:12]
        [RETURN_STMT] <anonymous> [test.cpp:13]
          [DECL_REF_EXPR] x [test.cpp:13]
```

---

#### Metadata Extractor

**The metadata extractor statically analyses a C++ source file and produces a structured JSON or HTML object describing the high-level declarations found in the file. It extracts top-level function definitions, structs, classes, enums, and global variables.**

##### JSON Schema

**The output is a dictionary with the following top-level keys:**

```
{
  "functions": [...],
  "structs": [...],
  "classes": [...],
  "globals": [...],
  "enums": [...]
}
```

**Each value is an array containing objects specific to that declaration type.**

###### `functions`

**An array of function declarations found in the main source file.**

**Each function object has the following fields:**

```
{
  "name": "<function_name>",
  "parameters": ["<param1>", "<param2>", ...],
  "location": "<file_path>:<line_number>"
}
```

###### `structs`

**An array of **`struct` declarations.

```
{
  "name": "<struct_name>",
  "location": "<file_path>:<line_number>"
}
```

###### `classes`

**An array of **`class` declarations (including struct-class distinctions).

```
{
  "name": "<class_name>",
  "location": "<file_path>:<line_number>"
}
```

###### `globals`

**Top-level global or static variable declarations.**

```
{
  "name": "<variable_name>",
  "location": "<file_path>:<line_number>"
}
```

###### `enums`

**Enum declarations found in the source file.**

```
{
  "name": "<enum_name>",
  "location": "<file_path>:<line_number>"
}
```

##### Example Output

```
{
  "functions": [
    {
      "name": "whisper_tokenize",
      "parameters": ["ctx", "text", "tokens", "n_max_tokens"],
      "location": "test/test_files/example.cpp:3909"
    }
  ],
  "structs": [
    {
      "name": "whisper_config",
      "location": "test/test_files/example.cpp:123"
    }
  ],
  "classes": [],
  "globals": [],
  "enums": [
    {
      "name": "whisper_result_type",
      "location": "test/test_files/example.cpp:78"
    }
  ]
}
```

---

#### Class Extractor

**The class extractor statically analyses a C++ source file and produces a structured JSON or HTML object describing each class found in the file. For each class, it extracts the class name, base classes, template status, methods, and member variables.**

##### JSON Schema

**Each item in the top-level array represents a single class and includes the following structure:**

```
{
  "name": "<class_name>",
  "location": "<file_path>:<line_number>",
  "is_template": <true_or_false>,
  "bases": ["<base_class1>", "<base_class2>", ...],
  "methods": [
    {
      "name": "<method_name>",
      "return_type": "<return_type>",
      "parameters": ["<param1>", "<param2>", ...],
      "access": "AccessSpecifier.PUBLIC|PRIVATE|PROTECTED",
      "location": "<file_path>:<line_number>"
    }
  ],
  "members": [
    {
      "name": "<member_name>",
      "type": "<type_string>",
      "access": "AccessSpecifier.PUBLIC|PRIVATE|PROTECTED",
      "location": "<file_path>:<line_number>"
    }
  ],
  "access": "AccessSpecifier.PUBLIC|PRIVATE|PROTECTED"
}
```

##### Fields Description

| **Field** | **Type**     | **Description**                                                                |
| --------------- | ------------------ | ------------------------------------------------------------------------------------ |
| `name`        | **string**   | **Class name.**                                                                |
| `location`    | **string**   | **Source file and line number where the class is defined.**                    |
| `is_template` | **boolean**  | **Whether the class is a template.**                                           |
| `bases`       | **string[]** | **Names of base classes (if any).**                                            |
| `methods`     | **object[]** | **Member functions with signature and access information.**                    |
| `members`     | **object[]** | **Data members, their types and visibility.**                                  |
| `access`      | **string**   | **The access level of the class itself. Usually PUBLIC (default in structs).** |

##### Example Output

```
[
  {
    "name": "whisper_context",
    "location": "example.cpp:943",
    "is_template": false,
    "bases": [],
    "methods": [],
    "members": [
      {
        "name": "t_load_us",
        "type": "int",
        "access": "AccessSpecifier.PUBLIC",
        "location": "example.cpp:944"
      },
      {
        "name": "state",
        "type": "whisper_state *",
        "access": "AccessSpecifier.PUBLIC",
        "location": "example.cpp:955"
      }
    ],
    "access": "AccessSpecifier.PUBLIC"
  }
]
```

---

#### Function Extractor

**The function extractor performs detailed static analysis on C++ source files to collect rich metadata about each top-level function. The output is a JSON or HTML object where each key is a function name, and each value contains documentation, signatures, body analysis, and relevant structural information.**

##### JSON Schema

**Each key is a function name, and each value is a dictionary with the following structure:**

```
{
  "doc": {
    "short_description": "",
    "long_description": "",
    "full": ""
  },
  "args": ["<arg1>", "<arg2>", ...],
  "annotated_arg_types": {
    "<arg_name>": "<arg_type>"
  },
  "annotated_return_type": "<return_type>",
  "min_max_lineno": {
    "min_lineno": <start_line>,
    "max_lineno": <end_line>
  },
  "class_name": "<enclosing_class_or_null>",
  "is_method": true/false,
  "is_constructor": true/false,
  "is_destructor": true/false,
  "is_static": true/false,
  "is_virtual": true/false,
  "access": "AccessSpecifier.PUBLIC|PRIVATE|PROTECTED|null",
  "has_body": true/false,
  "functions": {},
  "calls": ["<called_func1>", ...],
  "returns": ["<return_expression>", ...],
  "store_vars_calls": {},
  "source": "<entire_source_code_as_string>"
}
```

##### Fields Description

| **Field**           | **Type**        | **Description**                                                           |
| ------------------------- | --------------------- | ------------------------------------------------------------------------------- |
| `doc`                   | **object**      | **Optional docstrings or extracted comments.**                            |
| `args`                  | **string[]**    | **List of argument names.**                                               |
| `annotated_arg_types`   | **dict**        | **Mapping of argument names to their types.**                             |
| `annotated_return_type` | **string**      | **Return type of the function.**                                          |
| `min_max_lineno`        | **dict**        | **Line number range of the function body in the file.**                   |
| `class_name`            | **string/null** | **Name of the class if it is a method.**                                  |
| `is_method`             | **boolean**     | **Whether the function is a method.**                                     |
| `is_constructor`        | **boolean**     | **Whether the function is a constructor.**                                |
| `is_destructor`         | **boolean**     | **Whether the function is a destructor.**                                 |
| `is_static`             | **boolean**     | **Whether the function is static.**                                       |
| `is_virtual`            | **boolean**     | **Whether the method is virtual (if applicable).**                        |
| `access`                | **string/null** | **Access specifier if part of a class (e.g.**`AccessSpecifier.PUBLIC`). |
| `has_body`              | **boolean**     | **Whether the function has an implementation body.**                      |
| `functions`             | **object**      | **Nested or local functions (if any).**                                   |
| `calls`                 | **string[]**    | **List of function names called inside this function.**                   |
| `returns`               | **string[]**    | **Expressions returned by this function.**                                |
| `store_vars_calls`      | **object**      | **Placeholder for any variable/function call assignments.**               |
| `source`                | **string**      | **Full source code of the function body, flattened as a string.**         |

##### Example Output

```
{
  "whisper_log_set": {
    "doc": {
      "short_description": "",
      "long_description": "",
      "full": ""
    },
    "args": ["log_callback", "user_data"],
    "annotated_arg_types": {
      "log_callback": "int",
      "user_data": "void *"
    },
    "annotated_return_type": "void",
    "min_max_lineno": {
      "min_lineno": 7462,
      "max_lineno": 7466
    },
    "class_name": null,
    "is_method": false,
    "is_constructor": false,
    "is_destructor": false,
    "is_static": false,
    "is_virtual": false,
    "access": "AccessSpecifier.PUBLIC",
    "has_body": true,
    "functions": {},
    "calls": [],
    "returns": [],
    "store_vars_calls": {},
    "source": "void whisper_log_set (...) { ... }"
  }
}
```

---

#### Main Function Detector

**The main detector scans C++ source files to identify the **`main` function and extract specific structural features from it. The output is a JSON or HTML object mapping each source file to a list of `main` function occurrences and their extracted attributes.

##### JSON Schema

**Each key in the top-level object is a file name, and its value is an array of objects representing **`main` function declarations found in that file:

```
{
  "<filename>.cpp": [
    {
      "line": <line_number>,
      "column": <column_number>,
      "feature": {
        "called_functions": ["func1", "func2", ...],
        "variables_used": ["var1", "var2", ...],
        "has_return": true/false
      }
    }
  ]
}
```

##### Fields Description

| **Field**      | **Type**     | **Description**                                                  |
| -------------------- | ------------------ | ---------------------------------------------------------------------- |
| `filename.cpp`     | **string**   | **Name of the source file containing the** `main`function.     |
| `line`             | **integer**  | **Line number where the** `main`function is declared.          |
| `column`           | **integer**  | **Column index of the** `main`keyword.                         |
| `called_functions` | **string[]** | **List of functions that are called inside** `main`.           |
| `variables_used`   | **string[]** | **List of all variable names used in the body of** `main`.     |
| `has_return`       | **boolean**  | **Whether the function explicitly includes a return statement.** |

##### Example Output

```
{
  "main_with_calls.cpp": [
    {
      "line": 7,
      "column": 5,
      "feature": {
        "called_functions": [
          "init",
          "run"
        ],
        "variables_used": [
          "init",
          "run"
        ],
        "has_return": true
      }
    }
  ]
}
```

---

#### Body Detector

**The body detector statically analyses C++ source files to identify all top-level function definitions, extracting their signature information including name, return type, parameters, and location.**

##### JSON Schema

**Each key in the top-level dictionary is a source filename (e.g. **`main.cpp`), and its value is a list of function descriptors:

```
{
  "<filename>.cpp": [
    {
      "name": "<function_name>",
      "return_type": "<type>",
      "line": <line_number>,
      "column": <column_number>,
      "parameters": [
        {
          "name": "<parameter_name>",
          "type": "<parameter_type>"
        }
      ]
    }
  ]
}
```

##### Fields Description

| **Field** | **Type**     | **Description**                                    |
| --------------- | ------------------ | -------------------------------------------------------- |
| `name`        | **string**   | **Name of the function**                           |
| `return_type` | **string**   | **Declared return type**                           |
| `line`        | **integer**  | **Line number where the function begins**          |
| `column`      | **integer**  | **Column position of the function keyword**        |
| `parameters`  | **object[]** | **Array of parameter descriptors (name and type)** |

##### Example Output

```
{
  "main_with_calls.cpp": [
    {
      "name": "init",
      "return_type": "int",
      "line": 1,
      "column": 5,
      "parameters": []
    },
    {
```

---

#### Call Graph Extractor

**The call graph extractor statically analyses C++ source files and produces a call graph for each function defined within. Each graph represents which functions are called by a given function, including free functions and (optionally) class methods.**

##### JSON Schema

**The top-level JSON object is a dictionary where each key is a file path. The value is itself a dictionary that maps function names to the list of functions they call.**

```
{
  "<file_path>": {
    "<function_name>": ["<callee1>", "<callee2>", ...]
  }
}
```

##### Fields Description

| **Field**     | **Type**     | **Description**                                          |
| ------------------- | ------------------ | -------------------------------------------------------------- |
| `<file_path>`     | **string**   | **Path to the source file being analysed**               |
| `<function_name>` | **string**   | **Name of a function defined in the file**               |
| `[...]`           | **string[]** | **Names of functions that this function directly calls** |

##### Example Output

```
{
  "test/test_files/test_call_graph_extractor/simple_calls.cpp": {
    "bar": [],
    "foo": ["bar"],
    "main": ["foo"]
  }
}
```

---

#### Inline Comment Extractor

**This inline comment extractor parses C++ source files using Clang's AST interface to retrieve inline documentation comments (e.g., Doxygen-style **`///` or `/** */`) associated with top-level declarations such as functions, classes, constructors, and methods.

**It is designed to capture developer-written documentation strings and provide structured metadata for each relevant symbol.**

**Each item in the JSON array represents a single declaration and its associated documentation comment.**

##### JSON Schema

**Each object in the output array has the following keys:**

| **Key** | **Type**   | **Description**                                                                                                    |
| ------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `type`      | **string** | **Type of the declaration (e.g.,**`function_decl`,`class_decl`,`constructor`,`cxx_method`,`struct_decl`) |
| `name`      | **string** | **Name of the symbol (function, class, method, etc.)**                                                             |
| `location`  | **string** | **Formatted as** `<filename>:<line>`                                                                             |
| `comment`   | **string** | **The extracted raw docstring (including Doxygen markers)**                                                        |

##### Supported Declaration Types

* `function_decl` – Free-standing functions
* `class_decl` – C++ class definitions
* `struct_decl` – Struct definitions
* `constructor` – Class constructors
* `cxx_method` – Member functions
* *(Optional extension: `field_decl` for inline field comments)*

##### Example Output

```
[
  {
    "type": "function_decl",
    "name": "add",
    "location": "example_4.cpp:3",
    "comment": "/// Adds two integers and returns the result.\n/// This is a simple arithmetic function."
  },
  {
    "type": "class_decl",
    "name": "Point",
    "location": "example_4.cpp:23",
    "comment": "/**\n * A class that represents a 2D point.\n */"
  },
  {
    "type": "constructor",
    "name": "Point",
    "location": "example_4.cpp:27",
    "comment": "/// Default constructor that sets x and y to 0"
  },
  {
    "type": "cxx_method",
    "name": "getX",
    "location": "example_4.cpp:35",
    "comment": "/// Gets the X coordinate"
  },
  {
    "type": "struct_decl",
    "name": "Config",
    "location": "example_4.cpp:54",
    "comment": "/**\n * A struct for holding configuration values.\n */"
  }
]
```

---

### Non-AST Metadata Analysis

**These modules analyse file system structure, build configuration, documentation, and other non-AST information critical to understanding the project:**

#### Project Info Extractor

**The Project Info Extractor statically analyzes a C++ project repository and extracts key metadata including README content, license information, and GitHub star count.**

##### JSON Schema

**The extracted information is returned as a JSON object with the following structure:**

```
{
  "readme": "<string>",
  "license": {
    "type": "<string>",
    "text": "<string>"
  },
  "stars": <integer>
}
```

##### Field Descriptions

* `readme`  **
  **A string containing the raw content of the repository’s README file. May include Markdown syntax, images, links, and badges.
* `license`  **
  **An object with:
  * `type`: The detected license type (e.g., `MIT`, `Apache-2.0`, `GPL-3.0`)
  * `text`: Full license text, typically from `LICENSE` or similar file.
* `stars`  **
  **An integer count of GitHub stars indicating the project's popularity.

##### Example Output

```
{
  "readme": "<img src=\"https://user-images.githubusercontent.com/576385/...\" alt=\"{fmt}\" width=\"25%\"/>\n\n{fmt} is an open-source formatting library providing a fast and safe alternative to C stdio and C++ iostreams...",
  "license": {
    "type": "MIT",
    "text": "Permission is hereby granted, free of charge, to any person obtaining a copy of this software..."
  },
  "stars": 22130
}
```

---

#### Build Parser

**The Build Parser analyses C++ build configuration files (such as Makefiles and CMakeLists) to extract metadata about build targets, source files, dependencies, and execution instructions.**

##### JSON Schema

**The parser returns a dictionary where each key is a directory name representing a detected project. The value is a dictionary with the following structure:**

```
{
  "type": "<string>",
  "installation": "<string>",
  "run": ["<string>", ...],
  "project_name": "<string>",
  "targets": ["<string>", ...],
  "source_files": ["<string>", ...],
  "dependencies": ["<string>", ...],
  "warnings": ["<string>", ...],
  "error": null | "<string>"
}
```

##### Field Descriptions

* `type` — the project type: `library`, `package`, or `unknown`.
* `installation` — the shell command used to build the project.
* `run` — list of shell commands to run executables produced by the project (if any).
* `project_name` — the name of the target or project (for CMake projects only).
* `targets` — list of make targets (available for Makefile projects).
* `source_files` — list of C++ source files detected in the build config.
* `dependencies` — third-party libraries required by the project.
* `warnings` — non-critical issues detected while parsing the build configuration.
* `error` — any critical parsing error; null if successful.

##### Example Output

```
{
  "makefile_simple": {
    "type": "script",
    "installation": "make",
    "run": [],
    "targets": ["all", "clean", "main.o", "myapp", "utils.o"],
    "source_files": ["main.cpp", "utils.cpp"],
    "dependencies": ["m", "pthread"],
    "warnings": [],
    "error": null
  },
  "cmake_with_exe": {
    "type": "package",
    "installation": "cmake -S . -B build && cmake --build build",
    "run": ["./MyApp"],
    "project_name": "MyApp",
    "source_files": ["main.cpp", "utils.cpp"],
    "dependencies": ["OpenCV", "OpenCV::Core"],
    "warnings": [],
    "error": null
  },
  "cmake_with_lib": {
    "type": "library",
    "installation": "cmake -S . -B build && cmake --build build",
    "run": [],
    "project_name": "MyLib",
    "source_files": ["lib.cpp"],
    "dependencies": ["Boost", "Boost::boost"],
    "warnings": [],
    "error": null
  }
}
```

---

#### Dependencies Extractor

**The Dependencies Extractor statically analyses C++ source files and CMakeLists to extract both code-level **`#include` dependencies and CMake dependency declarations.

##### JSON Schema

**The output is a JSON object with the following top-level keys:**

```
{
  "external_includes": ["<header>", ...],
  "internal_includes": ["<relative_path>", ...],
  "cmake_dependencies": ["<package>", ...]
}
```

##### Field Descriptions

* `external_includes`: Standard or system-level includes (e.g., `<iostream>`).
* `internal_includes`: User-defined or local headers with relative paths (e.g., `"local_header.h"`, `"subdir/util.hpp"`).
* `cmake_dependencies`: Libraries or modules listed in `find_package`, `target_link_libraries`, or other CMake directives.

##### Example Output

```
{
  "external_includes": [
    "iostream",
    "vector"
  ],
  "internal_includes": [
    "local_header.h",
    "subdir/util.hpp"
  ],
  "cmake_dependencies": [
    "OpenCV",
    "PRIVATE",
    "Threads"
  ]
}
```

---

#### Structure Tree Generator

**The Structure Tree Extractor recursively scans a directory and returns a JSON or HTML representation of its file and folder hierarchy. This is useful for visualising the layout of C++ projects or any file-based codebase.**

##### JSON Schema

**The output is a tree-structured dictionary with the following fields:**

```
{
  "name": "<directory_or_file_name>",
  "type": "directory | file",
  "children": [ ... ] // Only present for directories
}
```

##### Field Descriptions

* `name`: Name of the file or directory.
* `type`: Either `"file"` or `"directory"`.
* `children`: Array of nested items (only present for directories).

##### Example Output

```
{
  "name": "test_example",
  "type": "directory",
  "children": [
    {
      "name": "local_header.h",
      "type": "file"
    },
    {
      "name": "main.cpp",
      "type": "file"
    },
    {
      "name": "no_includes.cpp",
      "type": "file"
    },
    {
      "name": "util.hpp",
      "type": "file"
    }
  ]
}
```

---

#### Test Detector

**This test detector scans a given directory of C++ source and test files to detect common test frameworks, such as GoogleTest, Catch2, doctest, and others. It also recognises non-standard, custom test code patterns.**

##### Top-Level Keys

```
{
  "test_files": [...],
  "framework": "<Most common framework detected>",
  "detected_macros": [...],
  "files_detail": [...],
  "framework_summary": {...}
}
```

###### `test_files`

**A flat list of all test source files that were analysed.**

```
[
  "example.cpp",
  "test_whitebox/nested_structs.cpp",
  "test_blackbox/tests/some_test.cpp",
  "test_macro/tests/test_math.cpp"
]
```

###### `framework`

**The most commonly detected framework across all files. If multiple frameworks are found, the one with the highest occurrence is selected.**

---

###### `detected_macros`

**A list of macro patterns associated with test frameworks. These are regular expressions used to detect test cases.**

```
[
  "\\bTEST\\s*\\(",
  "\\bTEST_CASE\\s*\\(",
  "\\bTest\\s*\\("
]
```

###### `files_detail`

**Detailed analysis for each file, including which frameworks are matched, macro signatures, and heuristics.**

**Each entry contains:**

* `path` (str): Path to the file
* `frameworks` (List[str]): Names of detected frameworks
* `macros` (List[str]): Matching test macros
* `includes` (List[str]): Include headers used
* `custom_signs` (List[str]): Additional custom test indicators
* `confidence` (float): Confidence score (0.0–1.0)

**Example:**

```
{
  "path": "test_test_macro/tests/test_math.cpp",
  "frameworks": [
    "GoogleTest",
    "CppUTest",
    "Criterion"
  ],
  "macros": [
    "\\bTEST\\s*\\(",
    "\\bTEST\\s*\\(",
    "\\bTest\\s*\\("
  ],
  "includes": [
    "#include\\s*[\"<]gtest/gtest\\.h[\">]"
  ],
  "custom_signs": [],
  "confidence": 0.7
}
```

###### `framework_summary`

**A count of how many times each framework was detected.**

```
{
  "Custom": 2,
  "GoogleTest": 1,
  "CppUTest": 1,
  "Criterion": 1,
  "Catch2": 1,
  "doctest": 1
}
```

---

#### Software Type Detector

**The software type detector analyses the structure and source of a C++ project to determine its software type, such as executable, library, or header-only package. It uses heuristics and code analysis to produce a classification along with supporting metadata.**

##### Top-Level Keys

```
{
  "type": "executable" | "library" | "header-only" | "mixed" | "unknown",
  "entry_points": [
    {
      "file": "<path/to/file.cpp>",
      "line": <int>
    }
  ],
  "confidence": <float>,
  "reason": "<string>"
}
```

###### `type`

**The determined software type:**

* `executable`: The project contains `main()` functions or build targets intended to be run.
* `library`: The project exposes functions, classes, or headers for reuse, with no `main()`.
* `header-only`: Contains only headers, with no source files compiled.
* `mixed`: A combination of executable and library targets.
* `unknown`: The type couldn't be confidently determined.

###### `entry_points`

**An array of locations of detected **`main()` functions or similar indicators that the project produces a runnable program.

**Each entry contains:**

* `file`: Relative path to the source file.
* `line`: Line number where the entry point (e.g. `main`) is found.

**Example:**

```
[
  {
    "file": "src/main.cpp",
    "line": 5
  }
]
```

###### `confidence`

**A float value between **`0.0` and `1.0` representing how confident the tool is in the classification. Higher values mean greater certainty.

###### `reason`

**A brief human-readable summary describing why a certain type was assigned. This may mention entry points, header-only patterns, or missing source files.**

**Example:**

```
"Project contains main() in src/main.cpp and has linkable targets"
```

---

#### Doxygen Parser

**This document defines the output format of the Doxygen parser module. It is designed to extract structured documentation from **`.xml` files generated by Doxygen when applied to C++ projects.

##### Top-Level Structure

```
{
  "functions": {
    "<function_name>": {
      "doc": {
        "short": "<short_description>",
        "long": "<long_description>"
      },
      "params": [
        {
          "name": "<parameter_name>",
          "type": "<parameter_type>"
        }
      ],
      "return_type": "<return_type>",
      "access": "public" | "protected" | "private"
    }
  },
  "classes": {
    "<class_name>": {
      "doc": {
        "short": "<short_description>",
        "long": "<long_description>"
      },
      "methods": {
        "<method_name>": {
          "doc": {
            "short": "<short_description>",
            "long": "<long_description>"
          },
          "params": [
            {
              "name": "<parameter_name>",
              "type": "<parameter_type>"
            }
          ],
          "return_type": "<return_type>",
          "access": "public" | "protected" | "private"
        }
      }
    }
  }
}
```

###### `functions`

**A dictionary mapping function names to their parsed documentation and signatures.**

**Each function includes:**

* **`doc.short`**: Brief description.
* **`doc.long`**: Extended documentation, typically the full comment block.
* **`params`**: List of parameter names and types.
* **`return_type`**: Function return type.
* **`access`**: Access level (default is `public` for non-member functions).

###### `classes`

**A dictionary mapping class or template names to their documentation and method listings.**

**Each class includes:**

* **`doc.short`**: Brief documentation for the class.
* **`doc.long`**: Extended documentation for the class.
* **`methods`**: Sub-dictionary of methods by name, with the same structure as entries under `functions`.
