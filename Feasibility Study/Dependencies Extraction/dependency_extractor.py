import re
import sys

def extract_includes(file_path):
    """Extract dependencies from #include statements in a single C/C++ source file."""
    includes = {
        "internal": set(),  # Custom header files
        "external": set()   # Standard or third-party libraries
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

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python dependency_extractor.py <source_file> <CMakeLists.txt>")
        sys.exit(1)
    
    source_file = sys.argv[1]
    cmake_file = sys.argv[2]
    
    dependencies = extract_includes(source_file)
    cmake_dependencies = extract_cmake_dependencies(cmake_file)
    
    output_file = "dependencies_output.txt"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"Extracted Dependencies from {source_file}\n")
        f.write(f"Internal Headers: {dependencies['internal']}\n")
        f.write(f"External Headers: {dependencies['external']}\n")
        f.write(f"CMake Dependencies: {cmake_dependencies}\n")
    
    print(f"Dependencies saved to {output_file}")
