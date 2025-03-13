import os
import sys
import json
import clang.cindex
import networkx as nx
import matplotlib.pyplot as plt

# Set the path to LLVM's lib directory based on 'brew info llvm' output
llvm_lib_path = "/opt/homebrew/Cellar/llvm/19.1.7_1/lib"
libclang_path = os.path.join(llvm_lib_path, "libclang.dylib")

if os.path.exists(libclang_path):
    clang.cindex.Config.set_library_file(libclang_path)
    print(f"Using libclang at: {libclang_path}")
else:
    raise RuntimeError(
        f"libclang not found at {libclang_path}. Please check if LLVM is installed correctly and the path is valid.")

# Check if a C++ file path is provided
if len(sys.argv) < 2:
    print("Usage: python clang_experiment.py <cpp_file>")
    sys.exit(1)

cpp_file = sys.argv[1]

if not os.path.exists(cpp_file):
    print(f"Error: File {cpp_file} does not exist.")
    sys.exit(1)

# Create a Clang index
index = clang.cindex.Index.create()

# Parse the C++ file
translation_unit = index.parse(cpp_file, args=['-std=c++17'])

# Define a function to extract function calls and construct a call graph
call_graph = nx.DiGraph()


def extract_call_graph(node, current_function=None):
    if node.kind == clang.cindex.CursorKind.FUNCTION_DECL:
        current_function = node.spelling
        call_graph.add_node(current_function)

    if node.kind == clang.cindex.CursorKind.CALL_EXPR and current_function:
        called_function = node.spelling
        call_graph.add_edge(current_function, called_function)

    for child in node.get_children():
        extract_call_graph(child, current_function)


# Generate call graph
extract_call_graph(translation_unit.cursor)

# Save call graph to JSON
call_graph_data = {
    "nodes": list(call_graph.nodes),
    "edges": list(call_graph.edges)
}
call_graph_output = "call_graph.json"
with open(call_graph_output, "w", encoding="utf-8") as f:
    json.dump(call_graph_data, f, indent=4)

# Visualize the call graph
plt.figure(figsize=(12, 9))  # Increase figure size
pos = nx.spring_layout(call_graph)
nx.draw(call_graph, pos, with_labels=True, node_size=3000, font_size=12, node_color='lightblue', edge_color='gray')
plt.title("Function Call Graph", fontsize=14)
plt.savefig("call_graph.png")
plt.show()

print(f"Call graph saved to {call_graph_output} and visualization saved to call_graph.png")