import argparse

def build_arg_parser():
    """
    Build and return the argument parser for the inspect4C++ command-line interface.

    This parser defines all supported CLI options including:
    - source file or directory input
    - AST display options
    - metadata, function, class, dependency extraction
    - output settings (JSON, HTML)
    - project metadata extraction
    - clang compilation arguments

    Returns:
        argparse.ArgumentParser: The configured argument parser instance.
    """
    parser = argparse.ArgumentParser(
        prog="inspect4cpp",
        description=(
        "inspect4C++ is a static analysis tool designed for C/C++ repositories, "
        "inspired by the successful inspect4py project in the Python ecosystem. "
        "Through static code analysis (SCA), it extracts various types of metadata from C/C++ source code—"
        "such as functions, classes, documentation comments, control flow, and dependencies—and outputs these "
        "in structured JSON format, enabling further visualization or integration with other tools."
    ),
        epilog=(
            "Example usage:\n"
            "  inspect4cpp main.cpp --verbose --show-ast --max-depth 3\n"
            "  inspect4cpp ./src/ --extract-metadata --output result.json\n"
            "  inspect4cpp file.cpp --extract-functions --output functions.json\n"
            "  inspect4cpp file.cpp --extract-dependencies --output deps.json"
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument(
    "path",
    help=(
        "Path to a C++ source file (e.g., main.cpp) or a directory containing C/C++ source files. "
        "If a directory is provided, the tool will search for C/C++ files with extensions like .cpp, .c, .h, or .hpp. "
        "Use --recursive to include subdirectories as well when a directory is given."
        )
    )

    parser.add_argument(
    "--recursive",
    action="store_true",
    help=(
        "When a directory is given as input, this option enables recursive traversal of all subdirectories. "
        "It searches for C and C++ source files (e.g., .cpp, .c, .h, .hpp) in all nested folders. "
        "By default, only files in the top-level directory are considered."
        )
    )
    
    parser.add_argument(
    "--show-ast",
    action="store_true",
    help=(
        "Print the Clang abstract syntax tree (AST) of the input C++ source file(s) in a hierarchical text format. "
        "This is useful for inspecting code structure and debugging parser behavior. "
        "You can combine this with --max-depth to limit the output depth, "
        "and --filter-kind to show only specific types of nodes (e.g., functions, classes)."
        )
    )
    
    parser.add_argument(
    "--max-depth",
    type=int,
    default=None,
    help=(
        "Limit the depth of AST node traversal when using --show-ast. "
        "A smaller number (e.g., 2 or 3) restricts output to higher-level constructs only. "
        "By default (None), the entire AST tree is printed."
        )
    )

    parser.add_argument(
    "--filter-kind",
    nargs="*",
    default=None,
    help=(
        "Filter AST output to only include specific Clang AST node kinds when used with --show-ast. "
        "Supports multiple values. Common kinds include: FunctionDecl, ClassDecl, CXXMethod, VarDecl. "
        "Use this to reduce visual clutter and focus on relevant code constructs."
        )
    )
    
    parser.add_argument(
    "--extract-metadata",
    action="store_true",
    help=(
        "Extract high-level structured metadata from the C++ AST. "
        "This includes global functions (name, parameters, location, doc), classes (methods, fields, access, doc), "
        "structs, global variables, and enumerations. "
        "Outputs data in a JSON-serializable format suitable for code analysis, indexing, or documentation generation."
        )
    )
    
    parser.add_argument(
    "--extract-classes",
    action="store_true",
    help=(
        "Extract detailed class definitions from the C++ source code, including class name, location, "
        "base classes, member fields, and methods. For each method, metadata such as parameters, return type, "
        "access specifier, const/virtual/static/pure-virtual qualifiers, and documentation comments are collected. "
        "The output is returned in structured JSON format, suitable for indexing, visualization, or documentation."
        )
    )

    parser.add_argument(
    "--extract-functions",
    action="store_true",
    help=(
        "Extract detailed metadata from C++ functions and methods. "
        "This includes argument names and types, return type annotations, access specifiers "
        "(public/private/etc.), function qualifiers (e.g., static, virtual, const, pure virtual), "
        "documentation comments, internal function calls, return statements, and variables assigned "
        "from other function calls. The output is structured in JSON format compatible with inspect4py-style analysis."
        )
    )

    parser.add_argument(
    "--extract-dependencies",
    action="store_true",
    help=(
        "Extract external and internal dependencies from the project, including:\n"
        "- Header files included via `#include` directives (system and local)\n"
        "- Libraries specified in the build configuration (e.g., CMakeLists.txt via find_package or target_link_libraries)\n"
        "This helps identify what libraries and modules the project depends on at both source and build levels."
        )
    )

    parser.add_argument(
    "--extract-build-info",
    action="store_true",
    help=(
        "Extract project-level build metadata by analyzing CMakeLists.txt or Makefile. "
        "This includes project name, build system type (CMake or Make), source files used, "
        "targets, run commands, and inferred installation instructions. "
        "Useful for understanding the structure and dependencies of the C++ project."
        )
    ) 

    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Only check if parsing succeeds without printing diagnostics or AST."
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed diagnostic information."
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Path to a JSON file to save output results."
    )

    parser.add_argument(
        "--output-html",
        type=str,
        help="Path to an HTML file to render the output in HTML format."
    )

    parser.add_argument(
        "--clang-args",
        nargs="*",
        default=["-std=c++17"],
        help="Additional arguments to pass to Clang (e.g., -I include/, -DDEBUG)."
    )

    return parser