# AST Extraction Test

This folder is dedicated to testing the Clang-based AST extraction tool. It contains several example C++ files and a Python script to parse them.

## Files Overview

- **clang-experiment.py**  
  A Python script that utilizes Clang's Python bindings (`clang.cindex`) to parse C++ source files and output the abstract syntax tree (AST) structure to `ast_output.txt`.

- **ast_output.txt**  
  An example AST output file that displays the AST structure of one example C++ files.

- **example.cpp**  
  An example C++ source file containing various language constructs. This file is used to demonstrate the capabilities of the AST extraction tool.

- **example2.cpp**  
  Another example C++ file that illustrates more complex or alternative code structures for testing AST extraction.

- **example3.cpp**  
  A simple example file (e.g., for testing bracket matching) used for comparing and debugging the AST extraction results.

## How to Use

1. **Requirements**  
   - Python 3.13.x  
   - LLVM/Clang installed along with its Python bindings (`clang.cindex`).  
     (For instance, on macOS, LLVM can be installed via Homebrew.)  
   - Ensure that the `libclang` path configured in `clang-experiment.py` matches your system's setup.

2. **Running the Test**  
   Execute the following command in your terminal to generate the AST output:
   ```
   python clang-experiment.py <cpp_file>
   ```
   For example, to generate the AST for `example.cpp`, run:
   ```
   python clang-experiment.py example.cpp
   ```
   The AST output will be saved to `ast_output.txt`.

## Notes

- The script uses a hardcoded path for `libclang`. Adjust the `llvm_lib_path` in `clang-experiment.py` according to your system environment.
- The generated `ast_output.txt` shows the hierarchical structure of the source code, which helps in understanding the syntax and organization of the code.
- You can test with the provided example files or use your own C/C++ files for experimentation.

## Troubleshooting

- If you encounter an error indicating that `libclang` is not found, verify that LLVM is installed correctly and that the path in `clang-experiment.py` is correct.
- For other issues, consult the Clang Python bindings documentation or ensure that your source files adhere to the expected format.
