import re
import sys
import json


def extract_includes(file_path):
    """Extract dependencies from #include statements in a single C/C++ source file."""
    includes = {
        "internal": set(),  # Custom header files
        "external": set()  # Standard or third-party libraries
    }
    include_pattern = re.compile(r'#include\s+["<](.*?)[">]')

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            match = include_pattern.search(line)
            if match:
                header = match.group(1)
                if header.endswith('.h'):
                    if '/' in header or '\\' in header:
                        includes["internal"].add(header)
                    else:
                        includes["external"].add(header)
    return includes


def extract_cmake_dependencies(cmake_file):
    """Extract dependencies from CMakeLists.txt."""
    dependencies = set()
    cmake_patterns = [
        re.compile(r'find_package\(([^)]+)\)'),  # Extract find_package() calls
        re.compile(r'target_link_libraries\(.*?([A-Za-z0-9_-]+)\s*\)')  # Extract linked libraries
    ]

    with open(cmake_file, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            for pattern in cmake_patterns:
                match = pattern.search(line)
                if match:
                    dependencies.add(match.group(1))
    return dependencies


def extract_functions_and_classes(file_path):
    """Extract functions and class definitions from a C++ source file."""
    functions = []
    classes = []

    function_pattern = re.compile(r'\b([a-zA-Z_][a-zA-Z0-9_<>]*)\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\)')
    class_pattern = re.compile(r'\bclass\s+([a-zA-Z_][a-zA-Z0-9_]*)')

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            class_match = class_pattern.search(line)
            if class_match:
                classes.append({"name": class_match.group(1), "methods": []})
            function_match = function_pattern.search(line)
            if function_match:
                return_type, name, args = function_match.groups()
                functions.append(
                    {"name": name, "arguments": args.split(",") if args else [], "return_type": return_type})

    return functions, classes


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python jason_dependency_extractor.py <source_file> <CMakeLists.txt>")
        sys.exit(1)

    source_file = sys.argv[1]
    cmake_file = sys.argv[2]

    dependencies = extract_includes(source_file)
    cmake_dependencies = extract_cmake_dependencies(cmake_file)
    functions, classes = extract_functions_and_classes(source_file)

    output_data = {
        "source_file": source_file,
        "dependencies": {
            "internal_headers": list(dependencies["internal"]),
            "external_headers": list(dependencies["external"]),
            "cmake_dependencies": list(cmake_dependencies)
        },
        "functions": functions,
        "classes": classes
    }

    output_file = "dependencies_output.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4)

    print(f"Dependencies and extracted metadata saved to {output_file}")
