import os
import sys
import json
import clang.cindex

# Set the path to LLVM's lib directory based on 'brew info llvm' output
llvm_lib_path = "/opt/homebrew/Cellar/llvm/19.1.7_1/lib"
libclang_path = os.path.join(llvm_lib_path, "libclang.dylib")

if os.path.exists(libclang_path):
    clang.cindex.Config.set_library_file(libclang_path)
    print(f"Using libclang at: {libclang_path}")
else:
    raise RuntimeError(f"libclang not found at {libclang_path}. Please check if LLVM is installed correctly and the path is valid.")

# Check if a C++ file path is provided
if len(sys.argv) < 2:
    print("Usage: python jason_clang_experiment.py <cpp_file>")
    sys.exit(1)

cpp_file = sys.argv[1]

if not os.path.exists(cpp_file):
    print(f"Error: File {cpp_file} does not exist.")
    sys.exit(1)

# Create a Clang index
index = clang.cindex.Index.create()

# Parse the C++ file
translation_unit = index.parse(cpp_file, args=['-std=c++17'])

# Define a function to traverse the AST and store output in JSON format
def extract_ast(node):
    """ Recursively extracts AST structure into a JSON-compatible format. """
    return {
        "kind": str(node.kind),
        "spelling": node.spelling,
        "children": [extract_ast(child) for child in node.get_children()]
    }

# Generate AST structure
ast_data = extract_ast(translation_unit.cursor)

# Save AST output to JSON file
output_file = "ast_output.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(ast_data, f, indent=4)

print(f"AST output saved to {output_file}")
