import os
import re

def parse_cmake_project(project_dir: str, parsed_dirs=None) -> dict:
    """
    Recursively parse a C++ project's CMakeLists.txt files to extract build metadata.

    Args:
        project_dir (str): Root directory containing the top-level CMakeLists.txt.
        parsed_dirs (set, optional): Used to prevent revisiting directories in recursion.

    Returns:
        dict: A dictionary with the following keys:
            - type: "package", "library", or "unknown"
            - installation: Typical cmake build command
            - run: List of executable targets
            - project_name: Detected project name
            - source_files: List of source file paths (.cpp, .c, etc.)
            - dependencies: List of linked libraries or packages
            - warnings: Any parsing-related warnings
            - error: Error message if failure occurs
    """
    if parsed_dirs is None:
        parsed_dirs = set()

    if project_dir in parsed_dirs:
        return {}

    parsed_dirs.add(project_dir)
    cmake_file = os.path.join(project_dir, "CMakeLists.txt")

    result = {
        "type": "unknown",
        "installation": "cmake -S . -B build && cmake --build build",
        "run": [],
        "project_name": "UNKNOWN",
        "source_files": [],
        "dependencies": [],
        "warnings": [],
        "error": None
    }

    if not os.path.isfile(cmake_file):
        result["warnings"].append(f"CMakeLists.txt not found in {project_dir}")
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
    exe_targets = [name for name in exe_targets if not re.search(r"\$\{.*?\}", name)]
    result["run"] = sorted({f"./{name}" for name in exe_targets})

    if exe_targets:
        result["type"] = "package"
    elif lib_targets:
        result["type"] = "library"
    else:
        result["warnings"].append("No add_executable or add_library found.")

    # Extract source files
    result["source_files"] = re.findall(r"\b\S+\.(?:cpp|cc|cxx|c)\b", content, re.IGNORECASE)

    # Extract dependencies
    find_packages = re.findall(r"find_package\s*\(\s*([^\s\)]+)", content)
    all_links = re.findall(r"target_link_libraries\s*\([^\s\)]+\s+([^\)]+)\)", content)
    libraries = []
    for link in all_links:
        libraries.extend(re.findall(r"[A-Za-z0-9_:]+", link))
    result["dependencies"] = sorted(set(find_packages + libraries))

    # Recursively parse subdirectories
    subdirs = re.findall(r"add_subdirectory\s*\(\s*([^\s\)]+)", content)
    for sub in subdirs:
        sub_path = os.path.join(project_dir, sub)
        if os.path.isdir(sub_path):
            sub_result = parse_cmake_project(sub_path, parsed_dirs)
            for key in ("source_files", "dependencies", "warnings", "run"):
                result[key].extend(sub_result.get(key, []))

    for key in ("source_files", "dependencies", "warnings", "run"):
        result[key] = sorted(set(result[key]))

    return result


def parse_makefile_project(project_dir: str, parsed_dirs=None) -> dict:
    """
    Recursively parse a C++ project's Makefile(s) to extract build metadata.

    Args:
        project_dir (str): Root directory containing the Makefile.
        parsed_dirs (set, optional): Used to prevent revisiting directories in recursion.

    Returns:
        dict: A dictionary with the following keys:
            - type: "package", "library", or "unknown"
            - installation: Typical make build command
            - run: List of executable target names
            - targets: All declared make targets
            - source_files: List of source files used
            - dependencies: Linked libraries (e.g. pthread, m)
            - warnings: Any parsing-related warnings
            - error: Error message if reading/parsing failed
    """
    if parsed_dirs is None:
        parsed_dirs = set()

    if project_dir in parsed_dirs:
        return {}

    parsed_dirs.add(project_dir)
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
        result["warnings"].append(f"Makefile not found in {project_dir}")
        return result

    try:
        with open(makefile_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        result["error"] = f"Failed to read Makefile: {str(e)}"
        return result

    # Extract targets
    result["targets"] = sorted(set(re.findall(r"^(\w[\w\-\.]*)\s*:", content, re.MULTILINE)))

    # Detect executable commands (heuristic using -o)
    for tgt in result["targets"]:
        if tgt.lower() in ("clean", "all", "install"):
            continue
        pattern = rf"{tgt}:[\s\S]*?\n\s*(?:g\+\+|gcc)[^\n]*-o\s+{tgt}\b"
        if re.search(pattern, content, re.IGNORECASE):
            result["run"].append(f"./{tgt}")

    if result["run"]:
        result["type"] = "package"
    elif any("lib" in t for t in result["targets"]):
        result["type"] = "library"

    # Source files
    result["source_files"] = re.findall(r"\b([\w\/\.-]+\.(?:cpp|cc|cxx|c))\b", content)

    # Linked libraries
    result["dependencies"] = sorted(set(re.findall(r"-l(\w+)", content)))

    # Recursively parse sub-Makefiles
    subdirs = re.findall(r'(?:include\s+([\w\/\.\-]+Makefile)|\$\(\s*MAKE\s*\)\s+-C\s+([\w\/\.\-]+))', content)
    for match in subdirs:
        subdir = match[0] or match[1]
        sub_path = os.path.join(project_dir, os.path.dirname(subdir))
        if os.path.isdir(sub_path):
            sub_result = parse_makefile_project(sub_path, parsed_dirs)
            for key in ("source_files", "dependencies", "warnings", "run", "targets"):
                result[key].extend(sub_result.get(key, []))

    for key in ("source_files", "dependencies", "warnings", "run", "targets"):
        result[key] = sorted(set(result[key]))

    return result