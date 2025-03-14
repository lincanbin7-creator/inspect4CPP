# JSON Output Test

This folder contains scripts and test files for generating JSON-formatted outputs of AST and dependency extraction from C++ source code.

## Files Overview

- **json_clang_experiment.py**  
  A Python script that extracts the Abstract Syntax Tree (AST) from C++ source files using Clang and outputs it as a JSON file.

- **json_dependencies_extractor.py**  
  A Python script that extracts dependencies from C++ source files and `CMakeLists.txt`, saving the results in JSON format.

- **ast_output.json**  
  A JSON file containing the extracted AST structure of a C++ file.

- **dependencies_output.json**  
  A JSON file storing the extracted dependencies, including internal headers, external headers, and CMake dependencies.

- **CMakeLists.txt**  
  A CMake configuration file specifying project dependencies and build settings.

- **example.cpp, example2.cpp, example3.cpp**  
  Sample C++ source files used for testing AST and dependency extraction.

## How to Use

### Extract AST and Save as JSON
1. **Install Dependencies**  
   Ensure you have Clang installed and configured properly. You may need to set the correct `libclang` path in `json_clang_experiment.py`.
   ```bash
   pip install clang
   ```

2. **Run the AST Extraction Script**  
   Execute the script with a C++ file as input:
   ```bash
   python json_clang_experiment.py example.cpp
   ```
   This will generate `ast_output.json`.

### Extract Dependencies and Save as JSON
1. **Run the Dependency Extraction Script**  
   Execute the script with a C++ file and `CMakeLists.txt` as input:
   ```bash
   python json_dependencies_extractor.py example.cpp CMakeLists.txt
   ```
   This will generate `dependencies_output.json`.

## Output Files

- **ast_output.json**: Stores the AST structure in JSON format.
- **dependencies_output.json**: Contains extracted dependencies, categorized as:
  - Internal Headers: Custom headers from the same project.
  - External Headers: Third-party libraries.
  - CMake Dependencies: Libraries linked in `CMakeLists.txt`.

## Example Extracted Dependencies

From `dependencies_output.json`:
```json
{
    "internal_headers": [
        "openvino/whisper-openvino-encoder.h",
        "coreml/whisper-encoder.h"
    ],
    "external_headers": [
        "ggml-alloc.h",
        "whisper.h",
        "ggml.h",
        "ggml-backend.h",
        "ggml-cpp.h"
    ],
    "cmake_dependencies": [
        "MyApp",
        "OpenCV REQUIRED",
        "Boost REQUIRED"
    ]
}
```

## Troubleshooting

- **"libclang not found" error**  
  Ensure the correct LLVM installation path is set in `json_clang_experiment.py`.

- **No dependencies detected**  
  Verify that the input C++ file contains `#include` statements and CMakeLists has `find_package` or `target_link_libraries` directives.
