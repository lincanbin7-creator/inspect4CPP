# Call Graph Test

This folder contains scripts and test files for generating and visualizing function call graphs from C++ source code.

## Files Overview

- **call_graph.py**  
  A Python script that extracts function call relationships from C++ files using Clang and generates a call graph.

- **call_graph.json**  
  A JSON file containing the extracted function call graph structure.

- **call_graph.png**  
  A visual representation of the function call graph.

- **example.cpp, example2.cpp, example3.cpp**  
  Sample C++ source files used to test function call extraction.

## How to Use

1. **Install Dependencies**  
   Ensure you have LLVM/Clang installed and properly set up. If you're on macOS, install it using Homebrew:
   ```bash
   brew install llvm
   ```
   Install required Python libraries:
   ```bash
   pip install networkx matplotlib clang
   ```

2. **Run the Call Graph Generator**  
   Execute the script with a C++ file as input:
   ```bash
   python call_graph.py example.cpp
   ```
   This will generate `call_graph.json` and `call_graph.png`.

3. **View the Call Graph**  
   Open `call_graph.png` to visualize the function relationships.

## Output Files

- **call_graph.json**: Stores the function call graph in JSON format, listing function nodes and edges.
- **call_graph.png**: A graphical representation of function relationships.

## Troubleshooting

- **"libclang not found" error**  
  Ensure the correct LLVM installation path is set in `call_graph.py`.

- **No function calls detected**  
  Verify that the input C++ file contains function calls and is correctly formatted.
