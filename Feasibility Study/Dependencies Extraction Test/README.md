# Dependencies Extraction Test

This folder contains scripts and test files for extracting dependencies from C++ source code and CMakeLists files.

## Files Overview

- **dependency_extractor.py**  
  A Python script that scans C++ source files and CMakeLists.txt to identify dependencies.

- **dependencies_output.txt**  
  A text file containing the extracted dependencies, including internal headers, external headers, and CMake dependencies.

- **CMakeLists.txt**  
  A CMake configuration file specifying project dependencies and build instructions.

- **example.cpp, example2.cpp, example3.cpp**  
  Sample C++ source files used to test the dependency extraction.

## How to Use

1. **Install Dependencies**  
   Ensure you have Python installed, and install necessary dependencies:
   ```bash
   pip install regex
   ```

2. **Run the Dependency Extractor**  
   Execute the script with a C++ file and CMakeLists.txt as input:
   ```bash
   python dependency_extractor.py example.cpp CMakeLists.txt
   ```
   This will generate `dependencies_output.txt`.

3. **View the Extracted Dependencies**  
   Open `dependencies_output.txt` to check the detected internal and external dependencies.

## Output Files

- **dependencies_output.txt**: Contains extracted dependencies, categorized as:
  - Internal Headers: Custom headers from the same project.
  - External Headers: Third-party libraries.
  - CMake Dependencies: Libraries linked in the CMake configuration.

## Example Extracted Dependencies

From `dependencies_output.txt`:
```
Internal Headers: {'coreml/whisper-encoder.h', 'openvino/whisper-openvino-encoder.h'}
External Headers: {'whisper.h', 'ggml-cpp.h', 'ggml.h', 'ggml-backend.h', 'ggml-alloc.h'}
CMake Dependencies: {'Boost REQUIRED', 'MyApp', 'OpenCV REQUIRED'}
```

## Troubleshooting

- **"File not found" error**  
  Ensure the C++ source file and `CMakeLists.txt` exist in the specified paths.

- **No dependencies detected**  
  Verify that the input C++ file contains `#include` statements and CMakeLists has `find_package` or `target_link_libraries` directives.
