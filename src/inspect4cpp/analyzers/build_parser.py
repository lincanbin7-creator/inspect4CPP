import os
import re

def parse_cmake_project(project_dir):
    """
    Parse a C++ project's CMakeLists.txt to extract build metadata such as project name,
    targets, build commands, and source files. Compatible with inspect4py-style output.

    Args:
        project_dir (str): Path to the directory containing the CMakeLists.txt file.

    Returns:
        dict: Build metadata dictionary with keys:
            - type: "package", "library", or "unknown"
            - installation: Build command using cmake
            - run: List of executable targets
            - project_name: Extracted project name
            - source_files: List of .cpp/.c files (optional)
            - warnings: List of warning messages (optional)
            - error: Error message if parsing failed (optional)
    """
    cmake_file = os.path.join(project_dir, "CMakeLists.txt")
    result = {
        "type": "unknown",
        "installation": "manual",
        "run": [],
        "project_name": "UNKNOWN",
        "source_files": [],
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

    # Extract executable and library targets
    exe_matches = re.findall(r"add_executable\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)
    lib_matches = re.findall(r"add_library\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)

    result["run"] = list(sorted(set(f"./{name}" for name in exe_matches)))

    if exe_matches:
        result["type"] = "package"
    elif lib_matches:
        result["type"] = "library"
    else:
        result["warnings"].append("No add_executable or add_library targets found.")

    # Extract source files used in CMakeLists.txt
    result["source_files"] = re.findall(r"\b\S+\.(cpp|cxx|cc|c)\b", content, re.IGNORECASE)

    # Set installation command if valid
    result["installation"] = "cmake -S . -B build && cmake --build build"

    return result

def parse_makefile_project(project_dir):
    """
    Parse a C++ project's Makefile to extract build metadata such as build rules and targets.

    Returns:
        dict: {
            "type": "package" | "library" | "unknown",
            "installation": "make",
            "run": [ "./target" ],
            "targets": [ "target1", "target2" ],
            "source_files": [],
            "warnings": [],
            "error": None
        }
    """
    makefile_path = os.path.join(project_dir, "Makefile")
    result = {
        "type": "unknown",
        "installation": "make",
        "run": [],
        "targets": [],
        "source_files": [],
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

    # Naively extract targets: lines like "target: deps"
    target_lines = re.findall(r"^(\w[\w\-\.]*)\s*:", content, re.MULTILINE)
    result["targets"] = sorted(set(target_lines))

    # Attempt to find common main binary
    for tgt in target_lines:
        if "clean" in tgt.lower() or "all" in tgt.lower():
            continue
        if re.search(rf"\b{tgt}\b.*g\+\+|\bgcc\b", content):
            result["run"].append(f"./{tgt}")

    if result["run"]:
        result["type"] = "package"
    elif "lib" in " ".join(target_lines):
        result["type"] = "library"

    # Extract source files
    result["source_files"] = re.findall(r"\b([\w\/\.-]+\.(?:cpp|cc|cxx|c))\b", content)

    return result