import os
import re

def parse_cmake_project(project_dir):
    """
    Parse a C++ project's CMakeLists.txt file to extract build metadata,
    such as project name, build commands, and executable targets.

    Args:
        project_dir (str): Absolute or relative path to project directory.

    Returns:
        dict: Metadata describing how to build and run the C++ project. Format:
            {
                "type": "package" | "library" | "unknown",
                "installation": "cmake -S . -B build && cmake --build build",
                "run": [ "./target_name" ],
                "project_name": "MyProject" (optional)
            }
    """
    cmake_file = os.path.join(project_dir, "CMakeLists.txt")
    if not os.path.isfile(cmake_file):
        return {
            "type": "unknown",
            "installation": "manual",
            "run": [],
        }

    try:
        with open(cmake_file, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        return {
            "type": "unknown",
            "installation": "manual",
            "run": [],
            "error": f"Failed to read CMakeLists.txt: {str(e)}"
        }

    # Try to extract project name (optional)
    project_match = re.search(r"project\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)
    project_name = project_match.group(1) if project_match else "UNKNOWN"

    # Look for add_executable and add_library calls
    exe_matches = re.findall(r"add_executable\s*\(\s*([^\s\)]+)", content)
    lib_matches = re.findall(r"add_library\s*\(\s*([^\s\)]+)", content)

    run_targets = [f"./{name}" for name in exe_matches]

    if exe_matches:
        project_type = "package"
    elif lib_matches:
        project_type = "library"
    else:
        project_type = "unknown"

    return {
        "type": project_type,
        "installation": "cmake -S . -B build && cmake --build build",
        "run": run_targets,
        "project_name": project_name
    }