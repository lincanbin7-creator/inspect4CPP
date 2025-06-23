"""
cli.py

Command-line interface for parsing and analyzing C++ source files using libclang.

This script allows users to:
- Parse one or more C++ source files from a file or directory
- Optionally print diagnostics (warnings/errors)
- Optionally print AST (Abstract Syntax Tree) structure
- Filter AST output by type or maximum depth
- Extract metadata (e.g. function declarations)
- Extract detailed function-level information
- Extract class definitions
- Extract dependencies (function calls, includes, etc.)
- Extract build system metadata from CMakeLists.txt or Makefile
- Save results to a file with --output or render HTML with --output-html

Example usage:
    python cli.py main.cpp --verbose --show-ast --max-depth 3 --functions-only
    python cli.py ./src/ --show-ast --verbose --extract-metadata --output metadata.json
    python cli.py main.cpp --extract-functions --output functions.json
    python cli.py file.cpp --extract-dependencies --output deps.json
    python cli.py file.cpp --extract-classes --output classes.json
    python cli.py file.cpp --extract-functions --output out.json --output-html out.html
    python cli.py --extract-cmake tests/my_project --output cmake.json --output-html cmake.html
    python cli.py --extract-makefile tests/make_project --output make.json --output-html make.html
    python cli.py --extract-dir-tree ./my_project --output tree.json
"""

import argparse
import os
import json
from clang.cindex import CursorKind
from analyzers.ast_parser import (
    parse_cpp_file,
    parse_multiple_cpp_files,
    print_ast,
    collect_cpp_files,
    extract_metadata_from_ast
)
from analyzers.function_extractor import extract_functions
from inspect4cpp.analyzers.call_graph_extractor import extract_dependencies
from analyzers.call_graph_extractor import extract_call_graph
from analyzers.structure_tree import build_directory_tree
from analyzers.class_extractor import extract_classes
from analyzers.call_graph import json_output_to_html
from analyzers.build_parser import parse_cmake_project, parse_makefile_project
from analyzers.doxygen_parser import parse_doxygen_xml
from analyzers.project_info_extractor import extract_project_info

def main():
    """
    Entry point for the CLI tool.

    Parses command-line arguments and runs the C++ AST parser accordingly.
    Supports:
    - diagnostic output,
    - AST printing,
    - metadata extraction (functions, structs, globals, etc.),
    - function-level analysis,
    - class extraction,
    - dependency extraction,
    - and HTML rendering of output results.
    """

    parser = argparse.ArgumentParser(
        description="C++ AST Parser powered by libclang"
    )

    parser.add_argument(
        "path",
        nargs="?",
        default=None,
        help="Optional path to a C++ file or directory (required for AST-based analyses)"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print diagnostic messages (warnings/errors)"
    )

    parser.add_argument(
        "--show-ast",
        action="store_true",
        help="Print the AST structure to the console"
    )

    parser.add_argument(
        "--max-depth",
        type=int,
        default=None,
        help="Maximum depth of AST to print (0 = translation unit)"
    )

    parser.add_argument(
        "--functions-only",
        action="store_true",
        help="Only print function declarations from the AST"
    )

    parser.add_argument(
        "--extract-metadata",
        action="store_true",
        help="Extract structured metadata (functions, structs, etc.) from the AST"
    )

    parser.add_argument(
        "--extract-functions",
        action="store_true",
        help="Extract detailed function-level metadata from the AST"
    )

    parser.add_argument(
        "--extract-classes",
        action="store_true",
        help="Extract class definitions and related metadata from the AST"
    )

    parser.add_argument(
        "--extract-dependencies",
        action="store_true",
        help="Extract structural dependencies (calls, includes, etc.) from the AST"
    )
    
    parser.add_argument(
    "--extract-call-graph",
    action="store_true",
    help="Extract function call graph (caller → callee) relationships from AST"
    )
    
    parser.add_argument(
    "--extract-dir-tree",
    type=str,
    help="Extract and output the C++ project's directory tree structure from a given root directory"
    )
    
    parser.add_argument(
    "--extract-cmake",
    type=str,
    help="Path to a CMake-based C++ project to extract build metadata"
    )
    
    parser.add_argument(
    "--extract-makefile",
    type=str,
    help="Path to a Makefile-based C++ project to extract build metadata"
    )
    
    parser.add_argument(
    "--extract-docs-from-xml",
    type=str,
    help="Path to Doxygen-generated XML directory for documentation extraction"
    )
    
    parser.add_argument(
    "--extract-project-info",
    type=str,
    help="Extract project info (README, LICENSE, stars) from a local path or GitHub URL"
    )

    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Path to save the output (diagnostics, AST or metadata)"
    )

    parser.add_argument(
        "--output-html",
        type=str,
        default=None,
        help="Path to save the rendered HTML output"
    )

    args = parser.parse_args()
    
    if args.extract_cmake:
        cmake_result = parse_cmake_project(args.extract_cmake)
        json_output = json.dumps(cmake_result, indent=2)

        if args.output:
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(json_output + "\n")
            print(f"[INFO] Saved JSON to {args.output}")
        else:
            print(json_output)

        if args.output_html:
            os.makedirs(os.path.dirname(args.output_html), exist_ok=True)
            json_output_to_html({"cmake_metadata": cmake_result}, output_path=args.output_html)
            print(f"[INFO] Saved HTML to {args.output_html}")
        return
    
    if args.extract_makefile:
        make_result = parse_makefile_project(args.extract_makefile)
        json_output = json.dumps(make_result, indent=2)

        if args.output:
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(json_output + "\n")
            print(f"[INFO] Saved JSON to {args.output}")
        else:
            print(json_output)

        if args.output_html:
            os.makedirs(os.path.dirname(args.output_html), exist_ok=True)
            json_output_to_html({"makefile_metadata": make_result}, output_path=args.output_html)
            print(f"[INFO] Saved HTML to {args.output_html}")
        return
    
    if args.extract_docs_from_xml:
        docs = parse_doxygen_xml(args.extract_docs_from_xml)
        json_output = json.dumps(docs, indent=2, ensure_ascii=False)

        if args.output:
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(json_output + "\n")
            print(f"[INFO] Saved documentation JSON to {args.output}")
        else:
            print(json_output)

        if args.output_html:
            os.makedirs(os.path.dirname(args.output_html), exist_ok=True)
            json_output_to_html({"docs": docs}, output_path=args.output_html)
            print(f"[INFO] Saved HTML documentation to {args.output_html}")
        return
    
    if args.extract_dir_tree:
        tree = build_directory_tree(args.extract_dir_tree)
        json_output = json.dumps(tree, indent=2)

        if args.output:
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(json_output + "\n")
            print(f"[INFO] Saved directory tree to {args.output}")
        else:
            print(json_output)

        if args.output_html:
            os.makedirs(os.path.dirname(args.output_html), exist_ok=True)
            json_output_to_html({"directory_tree": tree}, output_path=args.output_html)
            print(f"[INFO] Saved HTML tree to {args.output_html}")
        return
    
    if args.extract_project_info:
        project_info = extract_project_info(args.extract_project_info)
        json_output = json.dumps(project_info, indent=2)

        if args.output:
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(json_output + "\n")
            print(f"[INFO] Saved project info to {args.output}")
        else:
            print(json_output)

        if args.output_html:
            os.makedirs(os.path.dirname(args.output_html), exist_ok=True)
            json_output_to_html(project_info, output_path=args.output_html)
            print(f"[INFO] Saved HTML project info to {args.output_html}")
        return
    
    # === Auto set default output paths in "outputs/" directory ===
    default_output_dir = "outputs"
    os.makedirs(default_output_dir, exist_ok=True)
    
    try:
        filepaths = collect_cpp_files(args.path)
    except ValueError as e:
        print(f"[ERROR] {e}")
        return

    # Set default JSON output path
    if args.output is None and len(filepaths) == 1:
        base = os.path.splitext(os.path.basename(filepaths[0]))[0]
        args.output = os.path.join(default_output_dir, f"{base}.json")
    elif args.output:
        args.output = os.path.join(default_output_dir, os.path.basename(args.output))

    # Set default HTML output path
    if args.output_html is None and len(filepaths) == 1:
        base = os.path.splitext(os.path.basename(filepaths[0]))[0]
        args.output_html = os.path.join(default_output_dir, f"{base}.html")
    elif args.output_html:
        args.output_html = os.path.join(default_output_dir, os.path.basename(args.output_html))

    output_file = open(args.output, "w", encoding="utf-8") if args.output else None
    filter_kinds = {CursorKind.FUNCTION_DECL} if args.functions_only else None

    metadata_results = {}
    function_results = {}
    class_results = {}
    dependency_results = {}

    if len(filepaths) == 1:
        filepath = filepaths[0]
        print(f"Parsing single file: {filepath}")
        if output_file:
            output_file.write(f"Parsing single file: {filepath}\n")

        result = parse_cpp_file(
            filepath,
            verbose=args.verbose,
            show_ast=False,
            output=output_file
        )

        print("\n=== Parse Result ===")
        print(f"File: {filepath}")
        print("Status: Success" if result["success"] else "Failed")
        if output_file:
            output_file.write("\n=== Parse Result ===\n")
            output_file.write(f"File: {filepath}\n")
            output_file.write(f"Status: {'Success' if result['success'] else 'Failed'}\n")

        if not result["success"]:
            print("\nDiagnostics:")
            for d in result["diagnostics"]:
                print(" -", d)
                if output_file:
                    output_file.write(" - " + d + "\n")

        if args.show_ast and result["tu"]:
            print("\n=== AST ===")
            if output_file:
                output_file.write("\n=== AST ===\n")
            print_ast(
                result["tu"].cursor,
                max_depth=args.max_depth,
                filter_kinds=filter_kinds,
                output=output_file
            )

        if args.extract_metadata and result["tu"]:
            metadata = extract_metadata_from_ast(result["tu"].cursor)
            metadata_results[filepath] = metadata

        if args.extract_functions and result["tu"]:
            functions = extract_functions(result["tu"].cursor, file_path=filepath)
            function_results[filepath] = functions

        if args.extract_call_graph and result["tu"]:
            call_map = extract_call_graph(result["tu"].cursor)
            call_graph_results = {filepath: call_map}

        if args.extract_classes and result["tu"]:
            classes = extract_classes(result["tu"].cursor)
            class_results[filepath] = classes

        if args.extract_dependencies and result["tu"]:
            dependencies = extract_dependencies(result["tu"].cursor, file_path=filepath)
            dependency_results[filepath] = dependencies

    else:
        for filepath in filepaths:
            print(f"\nParsing file: {filepath}")
            if output_file:
                output_file.write(f"\nParsing file: {filepath}\n")

            result = parse_cpp_file(
                filepath,
                verbose=args.verbose,
                show_ast=args.show_ast,
                output=output_file
            )

            if args.extract_metadata and result["tu"]:
                metadata = extract_metadata_from_ast(result["tu"].cursor)
                metadata_results[filepath] = metadata

            if args.extract_functions and result["tu"]:
                functions = extract_functions(result["tu"].cursor, file_path=filepath)
                function_results[filepath] = functions
                
            if args.extract_call_graph and result["tu"]:
                call_map = extract_call_graph(result["tu"].cursor)
                call_graph_results = {filepath: call_map}

            if args.extract_classes and result["tu"]:
                classes = extract_classes(result["tu"].cursor)
                class_results[filepath] = classes

            if args.extract_dependencies and result["tu"]:
                dependencies = extract_dependencies(result["tu"].cursor, file_path=filepath)
                dependency_results[filepath] = dependencies

    if args.extract_metadata or args.extract_functions or args.extract_classes or args.extract_dependencies:
        combined_output = {}
        if metadata_results:
            combined_output["metadata"] = metadata_results
        if function_results:
            combined_output["functions"] = function_results
        if args.extract_call_graph:
            combined_output["call_graph"] = call_graph_results
        if class_results:
            combined_output["classes"] = class_results
        if dependency_results:
            combined_output["dependencies"] = dependency_results

        json_output = json.dumps(combined_output, indent=2)
        if output_file:
            output_file.write(json_output + "\n")
            print(f"[INFO] Output written to {args.output}")
        else:
            print("\n=== Extracted Output ===")
            print(json_output)

        if args.output_html:
            json_output_to_html(combined_output, output_path=args.output_html)
            print(f"[INFO] HTML output saved to {args.output_html}")

    if output_file:
        output_file.close()

if __name__ == "__main__":
    main()