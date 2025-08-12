"""
build_parser.py
====================================================================

Static parsing utilities for C and C++ projects that use either CMake
(`CMakeLists.txt`) or Makefile build systems.

These parsers **do not** invoke cmake/make; they only read the build
configuration text to extract high-level metadata:

    - Project type ("package", "library", or "unknown")
    - Build targets (executables and libraries)
    - Source files
    - Linked dependencies
    - Suggested build and run commands
    - Warnings and non-fatal parse issues

This makes them suitable for:
    - Static analysis
    - Documentation generation
    - CI/CD build-file validation

--------------------------------------------------------------------
Supported Build Systems
--------------------------------------------------------------------

1. **CMake** (`CMakeLists.txt`)
   Extracts:
       * `project(...)` name
       * Executable targets from `add_executable(...)`
       * Library targets from `add_library(...)`
       * Source files (.cpp, .cc, .cxx, .c) mentioned in build files
       * Linked dependencies from `find_package(...)` and
         `target_link_libraries(...)`
       * Recursively parses subdirectories from `add_subdirectory(...)`

   Determines project type:
       * "package" if any executable targets exist
       * "library" if only library targets exist
       * "unknown" if neither

2. **Makefile**
   Extracts:
       * Declared targets (first token before `:`)
       * Executable targets via a compiler `-o` detection heuristic
       * Source files (.cpp, .cc, .cxx, .c)
       * Linked libraries from `-l<lib>` flags
       * Recursively parses sub-Makefiles or directories invoked via
         `$(MAKE) -C <dir>`

   Determines project type:
       * "package" if any runnable executable targets are detected
       * "library" if any target name contains "lib"
       * "unknown" otherwise

--------------------------------------------------------------------
Return Format
--------------------------------------------------------------------

Both functions return a `dict` with:
    type (str)            -- "package", "library", "unknown"
    installation (str)    -- Suggested build command
    run (list[str])        -- Suggested run commands (e.g. ["./app"])
    targets (list[str])    -- All discovered target names
    project_name (str)     -- CMake only: value from `project(...)`
    source_files (list[str]) -- Source file paths from build files
    dependencies (list[str]) -- Linked libraries or packages
    warnings (list[str])     -- Non-fatal parsing issues
    error (str|None)         -- Error message if parse failed

--------------------------------------------------------------------
"""

import os
import re


def parse_cmake_project(project_dir: str, parsed_dirs=None) -> dict:
    """
    Recursively parse a CMake project to extract build metadata.

    This parser searches for `CMakeLists.txt` in the given directory,
    and gathers information about targets, source files, dependencies,
    and run commands. If `add_subdirectory(...)` is found, it recurses
    into that subdirectory exactly once (avoiding infinite loops).

    Args:
        project_dir (str):
            Path to the directory containing the CMakeLists.txt.
        parsed_dirs (set|None):
            Internal recursion guard; set of already-parsed directories.

    Returns:
        dict: See module docstring for field definitions.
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
        "targets": [],
        "project_name": "UNKNOWN",
        "source_files": [],
        "dependencies": [],
        "warnings": [],
        "error": None,
    }

    if not os.path.isfile(cmake_file):
        result["warnings"].append(f"CMakeLists.txt not found in {project_dir}")
        return result

    try:
        content = open(cmake_file, "r", encoding="utf-8").read()
    except Exception as e:
        result["error"] = f"Failed to read CMakeLists.txt: {e}"
        return result

    # Project name
    m = re.search(r"project\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)
    if m:
        result["project_name"] = m.group(1)

    # Detect executable and library targets
    exe_targets = re.findall(
        r"add_executable\s*\(\s*([^\s\)]+)", content, re.IGNORECASE
    )
    lib_targets = re.findall(r"add_library\s*\(\s*([^\s\)]+)", content, re.IGNORECASE)

    # Ignore variable-based names like ${VAR}
    exe_targets = [t for t in exe_targets if not re.search(r"\$\{.*?\}", t)]
    lib_targets = [t for t in lib_targets if not re.search(r"\$\{.*?\}", t)]

    result["targets"].extend(exe_targets + lib_targets)
    result["run"] = sorted({f"./{name}" for name in exe_targets})

    # Type inference
    if exe_targets:
        result["type"] = "package"
    elif lib_targets:
        result["type"] = "library"
    else:
        result["warnings"].append("No add_executable or add_library found.")

    # Extract source files from CMake text
    result["source_files"] = re.findall(
        r"\b\S+\.(?:cpp|cc|cxx|c)\b", content, re.IGNORECASE
    )

    # Dependencies: find_package(...) + target_link_libraries(...)
    find_packages = re.findall(r"find_package\s*\(\s*([^\s\)]+)", content)
    all_links = re.findall(r"target_link_libraries\s*\([^\s\)]+\s+([^\)]+)\)", content)
    libraries = []
    for link in all_links:
        libraries.extend(re.findall(r"[A-Za-z0-9_:]+", link))
    result["dependencies"] = sorted(set(find_packages + libraries))

    # Recurse into subdirectories
    subdirs = re.findall(r"add_subdirectory\s*\(\s*([^\s\)]+)", content)
    for sub in subdirs:
        sub_path = os.path.join(project_dir, sub)
        if os.path.isdir(sub_path):
            sub_result = parse_cmake_project(sub_path, parsed_dirs)
            for key in ("source_files", "dependencies", "warnings", "run", "targets"):
                result[key].extend(sub_result.get(key, []))

    # Remove duplicates
    for key in ("source_files", "dependencies", "warnings", "run", "targets"):
        result[key] = sorted(set(result[key]))

    return result


def parse_makefile_project(project_dir: str, parsed_dirs=None) -> dict:
    """
    Recursively parse a Makefile-based project to extract build metadata.

    This parser:
        * Detects all declared targets
        * Identifies executable run targets by scanning for compiler
          invocations ending in `-o <target>` (supports g++, gcc,
          clang++, $(CC), $(CXX), $(LD))
        * Collects linked libraries from `-l<lib>` flags
        * Recurses into subdirectories called with `$(MAKE) -C <dir>`
          or includes of other Makefiles

    Args:
        project_dir (str):
            Path to directory containing a Makefile.
        parsed_dirs (set|None):
            Internal recursion guard; set of already-parsed directories.

    Returns:
        dict: See module docstring for field definitions.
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
        "error": None,
    }

    if not os.path.isfile(makefile_path):
        result["warnings"].append(f"Makefile not found in {project_dir}")
        return result

    try:
        content = open(makefile_path, "r", encoding="utf-8").read()
    except Exception as e:
        result["error"] = f"Failed to read Makefile: {e}"
        return result

    # All declared targets (first word before ':')
    result["targets"] = sorted(
        set(re.findall(r"^(\w[\w\-\.]*)\s*:", content, re.MULTILINE))
    )

    # Detect runnable executables:
    # Allow g++, gcc, clang++, $(CC), $(CXX), $(LD)
    compiler_pattern = r"(?:\$\(\s*(?:CXX|CC|LD)\s*\)|g\+\+|gcc|clang\+\+|clang)"
    for tgt in result["targets"]:
        if tgt.lower() in ("clean", "all", "install"):
            continue
        # Look for '-o <tgt>' in a compile/link command for this target
        pattern = rf"{re.escape(tgt)}:[\s\S]*?\n\s*{compiler_pattern}[^\n]*-o\s+\S*{re.escape(tgt)}\b"
        if re.search(pattern, content, re.IGNORECASE):
            result["run"].append(f"./{tgt}")

    # Type inference
    if result["run"]:
        result["type"] = "package"
    elif any("lib" in t for t in result["targets"]):
        result["type"] = "library"

    # Source files
    result["source_files"] = re.findall(r"\b([\w\/\.-]+\.(?:cpp|cc|cxx|c))\b", content)

    # Linked libraries
    result["dependencies"] = sorted(set(re.findall(r"-l(\w+)", content)))

    # Recurse into sub-Makefiles or $(MAKE) -C calls
    subdirs = re.findall(
        r"(?:include\s+([\w\/\.\-]+Makefile)|\$\(\s*MAKE\s*\)\s+-C\s+([\w\/\.\-]+))",
        content,
    )
    for match in subdirs:
        subdir = (match[0] or match[1]).strip()
        sub_path = os.path.join(project_dir, subdir)  # FIX: do not use dirname()
        if os.path.isdir(sub_path):
            sub_result = parse_makefile_project(sub_path, parsed_dirs)
            for key in ("source_files", "dependencies", "warnings", "run", "targets"):
                result[key].extend(sub_result.get(key, []))

    # Remove duplicates
    for key in ("source_files", "dependencies", "warnings", "run", "targets"):
        result[key] = sorted(set(result[key]))

    return result
