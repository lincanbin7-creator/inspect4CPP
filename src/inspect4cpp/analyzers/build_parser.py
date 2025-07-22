import os
import re

def parse_cmake_project(project_dir: str) -> dict:
    """
    Parse a C++ project's CMakeLists.txt to extract build metadata such as project name,
    targets, build commands, source files, and dependencies.

    Args:
        project_dir (str): Path to the directory containing the CMakeLists.txt file.

    Returns:
        dict: Build metadata dictionary with keys:
            - type: "package", "library", or "unknown"
            - installation: CMake build command
            - run: List of executable target paths
            - project_name: Extracted project name
            - source_files: List of source files
            - dependencies: List of external packages/libraries used
            - warnings: List of warnings
            - error: Error message if applicable
    """
    cmake_file = os.path.join(project_dir, "CMakeLists.txt")
    result = {
        "type": "unknown",
        "installation": "manual",
        "run": [],
        "project_name": "UNKNOWN",
        "source_files": [],
        "dependencies": [],
        "warnings": [],
        "error": None
    }

    if not os.path.isfile(cmake_file):
        result["warnings"].append("CMakeLists.txt not found.")
        return result

    try:
        with open(cmake_file, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        result["error"] = f"Failed to read CMakeLists.txt: {str(e)}"
        return result

    # Extract project name
    project_match = re.search(r"project\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)
    if project_match:
        result["project_name"] = project_match.group(1)

    # Detect targets
    exe_targets = re.findall(r"add_executable\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)
    lib_targets = re.findall(r"add_library\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)

    # Remove targets that contain variable references like ${...}
    exe_targets = [name for name in exe_targets if not re.search(r"\$\{.*?\}", name)]
    result["run"] = sorted({f"./{name}" for name in exe_targets})

    if exe_targets:
        result["type"] = "package"
    elif lib_targets:
        result["type"] = "library"
    else:
        result["warnings"].append("No add_executable or add_library targets found.")

    # Extract source files
    result["source_files"] = re.findall(r"\b\S+\.(?:cpp|cc|cxx|c)\b", content, re.IGNORECASE)

    # Extract find_package and linked libraries
    find_packages = re.findall(r"find_package\s*\(\s*([^\s\)]+)", content)
    link_libraries = re.findall(r"target_link_libraries\s*\([^\)]+\)\s*", content)
    all_links = re.findall(r"target_link_libraries\s*\([^\s\)]+\s+([^\)]+)\)", content)

    libraries = []
    for link in all_links:
        libs = re.findall(r"[A-Za-z0-9_:]+", link)
        libraries.extend(libs)

    result["dependencies"] = sorted(set(find_packages + libraries))
    result["installation"] = "cmake -S . -B build && cmake --build build"

    return result

def parse_makefile_project(project_dir: str) -> dict:
    """
    Parse a C++ project's Makefile to extract build metadata such as build rules,
    targets, source files, and dependencies (heuristic).

    This function attempts to detect:
    - Project type ("package" if executables are built, "library" if static/shared libraries, or "unknown")
    - Build method ("make")
    - Executable targets (by detecting g++/gcc with -o flags following the target definition)
    - Source files used (.cpp/.c)
    - Linked libraries (via -l flags)
    - Warnings or errors encountered during parsing

    Args:
        project_dir (str): Path to the directory containing the Makefile.

    Returns:
        dict: Build metadata dictionary with keys:
            - type (str): "package", "library", or "unknown"
            - installation (str): Build command, typically "make"
            - run (List[str]): List of executable targets (e.g., ["./myapp"])
            - targets (List[str]): Declared make targets
            - source_files (List[str]): All detected source files (.cpp/.c)
            - dependencies (List[str]): Linked libraries (e.g., ["m", "pthread"])
            - warnings (List[str]): Any parsing warnings
            - error (Optional[str]): Error message if parsing failed
    """
    makefile_path = os.path.join(project_dir, "Makefile")
    result = {
        "type": "unknown",
        "installation": "make",
        "run": [],
        "targets": [],
        "source_files": [],
        "dependencies": [],
        "warnings": [],
        "error": None
    }

    if not os.path.isfile(makefile_path):
        result["warnings"].append("Makefile not found.")
        return result

    try:
        with open(makefile_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        result["error"] = f"Failed to read Makefile: {str(e)}"
        return result

    # 1. Find all declared targets
    target_lines = re.findall(r"^(\w[\w\-\.]*)\s*:", content, re.MULTILINE)
    result["targets"] = sorted(set(target_lines))

    # 2. Detect executables by looking for g++/gcc with -o target pattern
    for tgt in result["targets"]:
        if tgt.lower() in ("clean", "all", "install"):
            continue
        # Look for g++ -o <target> following the target definition
        pattern = rf"{tgt}:[\s\S]*?\n\s*(?:g\+\+|gcc)[^\n]*-o\s+{tgt}\b"
        if re.search(pattern, content, re.IGNORECASE):
            result["run"].append(f"./{tgt}")

    if result["run"]:
        result["type"] = "package"
    elif any("lib" in t for t in result["targets"]):
        result["type"] = "library"

    # 3. Extract source files
    result["source_files"] = re.findall(r"\b([\w\/\.-]+\.(?:cpp|cc|cxx|c))\b", content)

    # 4. Extract linked libraries
    result["dependencies"] = sorted(set(re.findall(r"-l(\w+)", content)))

    return result