import os
import sys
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
    print("Usage: python clang-experiment.py <cpp_file>")
    sys.exit(1)

cpp_file = sys.argv[1]

if not os.path.exists(cpp_file):
    print(f"Error: File {cpp_file} does not exist.")
    sys.exit(1)

# Create a Clang index
index = clang.cindex.Index.create()

# Parse the C++ file
translation_unit = index.parse(cpp_file, args=['-std=c++17'])

# Define a function to traverse the AST and write output to a file
output_file = "ast_output.txt"

with open(output_file, "w", encoding="utf-8") as f:
    def print_ast(node, indent=0):
        line = "  " * indent + f"{node.kind}: {node.spelling}\n"
        f.write(line)
        for child in node.get_children():
            print_ast(child, indent + 1)

    # Write the AST output to the file
    print_ast(translation_unit.cursor)

print(f"AST output saved to {output_file}")
