import os
import platform
import clang.cindex
from clang.cindex import Config
import ctypes.util
import time
import concurrent.futures
import logging
import subprocess

# Setup logging - configure logging once at the top level
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def get_libclang_path():
    """
    Returns the path to the libclang shared library.

    This function first checks the 'LIBCLANG_PATH' environment variable. If it is set and the path exists,
    it returns that path. Otherwise, it falls back to guessing common installation paths based on the OS.
    
    Returns:
        str: Path to the libclang shared library.
    
    Raises:
        RuntimeError: If no valid path can be found.
    """
    # Check environment variable for LIBCLANG_PATH
    env_path = os.getenv("LIBCLANG_PATH")
    if env_path:
        if os.path.exists(env_path) and os.path.isfile(env_path):
            logger.info(f"Using libclang from environment: {env_path}")
            return env_path
        else:
            logger.warning(f"LIBCLANG_PATH is set but path does not exist or is not a file: {env_path}")

    # Fallback to automatic detection
    return guess_libclang_path()


def guess_libclang_path():
    """
    Attempts to locate the libclang shared library by checking common installation paths
    based on the current operating system.
    
    Returns:
        str: Path to the libclang shared library if found.
    
    Raises:
        RuntimeError: If no valid path is found.
    """
    # Try using system-provided lookup (with pkg-config or llvm-config if available)
    try:
        # Use pkg-config if available
        libname = subprocess.check_output(["pkg-config", "--libs", "clang"]).decode().strip()
        if libname and os.path.exists(libname):
            logger.info(f"Found libclang via pkg-config: {libname}")
            return libname
    except subprocess.CalledProcessError:
        pass  # If pkg-config fails, fall back to find_library

    # If pkg-config is not available, fallback to find_library
    libname = ctypes.util.find_library('clang')
    if libname and os.path.exists(libname):
        logger.info(f"Found libclang via system lookup: {libname}")
        return libname

    # Guess based on the OS
    system = platform.system()
    common_paths = []

    if system == "Darwin":  # macOS
        common_paths = [
            "/opt/homebrew/opt/llvm/lib/libclang.dylib",
            "/usr/local/opt/llvm/lib/libclang.dylib"
        ]
    elif system == "Linux":
        common_paths = [
            "/usr/lib/llvm-14/lib/libclang.so",
            "/usr/lib/llvm-15/lib/libclang.so",
            "/usr/lib/llvm-16/lib/libclang.so",
            "/usr/lib/x86_64-linux-gnu/libclang-14.so.1"
        ]
    elif system == "Windows":
        common_paths = [
            "C:/Program Files/LLVM/bin/libclang.dll",
            "C:/LLVM/bin/libclang.dll"
        ]
    else:
        raise RuntimeError(f"Unsupported operating system: {system}")

    for path in common_paths:
        if os.path.exists(path):
            logger.info(f"Found libclang at: {path}")
            return path

    # If no valid path is found, raise an error
    raise RuntimeError(f"libclang not found. Please install LLVM or set the LIBCLANG_PATH environment variable. "
                         f"System: {system}, Architecture: {platform.machine()}")

# Main part to get libclang path and set it in Clang config
try:
    # Get libclang path
    libclang_path = get_libclang_path()
    
    # Set libclang path in Clang config
    Config.set_library_file(libclang_path)
    logger.info(f"Successfully set libclang path: {libclang_path}")

except RuntimeError as e:
    # If libclang path is not found, log the error and exit gracefully
    logger.error(f"Error finding libclang path: {e}")
    # Optionally, raise the exception again or handle further
    raise

def parse_cpp_file(filepath, clang_args=None, check_only=False, verbose=False, show_ast=False, output=None):
    """
    Parses a C++ source file and optionally returns the AST and diagnostics.

    Args:
        filepath (str): Path to the C++ file to be parsed.
        clang_args (list[str], optional): List of compilation arguments like `-std=c++17`, `-I`, etc.
                                           Defaults to `['-std=c++17']` if not provided.
        check_only (bool): If `True`, only checks if parsing succeeds (without printing diagnostics or AST).
                           Defaults to `False`.
        verbose (bool): If `True`, prints diagnostics if any. Defaults to `False`.
        show_ast (bool): If `True`, prints the AST structure of the parsed file. Defaults to `False`.
        output (file-like, optional): If provided, output will be written here in addition to stdout.
                                      Defaults to `None`.

    Returns:
        dict: A dictionary containing the result of the parsing:
            {
                "success": bool,  # Whether parsing was successful (no errors in diagnostics).
                "tu": TranslationUnit or None,  # The parsed TranslationUnit (None if parsing failed).
                "diagnostics": list[str],  # List of diagnostics (warnings/errors) from the parsing process.
                "filepath": str  # The file path of the parsed C++ file.
            }

    Raises:
        FileNotFoundError: If the specified file does not exist.
        ValueError: If the provided path is not a valid file.
        TranslationUnitLoadError: If the translation unit could not be loaded.
    """
    # Ensure the file exists
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    if not os.path.isfile(filepath):
        raise ValueError(f"The path {filepath} is not a valid file.")

    # Create the 'outputs' directory if it doesn't exist
    output_dir = "outputs"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)  # Create the outputs directory if it doesn't exist

    # Set the path for the output file (e.g., AST file will be saved in the outputs folder)
    ast_output_path = os.path.join(output_dir, f"{os.path.basename(filepath)}_ast.txt")

    # Open the output file in write mode
    with open(ast_output_path, "w") as output_file:
        # Create an index for Clang
        index = clang.cindex.Index.create()
        clang_args = clang_args or ['-std=c++17']

        try:
            # Parse the C++ file with the provided clang arguments
            tu = index.parse(filepath, args=clang_args)
        except clang.cindex.TranslationUnitLoadError as e:
            logger.error(f"Error parsing {filepath}: {str(e)}")
            return {
                "success": False,
                "tu": None,
                "diagnostics": [str(e)],
                "filepath": filepath
            }
        except Exception as e:
            logger.error(f"Unexpected error while parsing {filepath}: {str(e)}")
            return {
                "success": False,
                "tu": None,
                "diagnostics": [f"Unexpected error: {e}"],
                "filepath": filepath
            }

        # Filter out diagnostics with severity >= 1 (warnings and errors)
        diagnostics = [str(d) for d in tu.diagnostics if d.severity >= 1]

        # If verbose is True, print diagnostics
        if verbose and diagnostics:
            diag_header = f"[Diagnostics] {filepath}:"
            print(diag_header)
            output_file.write(diag_header + "\n")
            for d in diagnostics:
                line = " - " + str(d)
                print(line)
                output_file.write(line + "\n")

        # If show_ast is True, print the AST
        if show_ast:
            ast_header = f"[AST] {filepath}:"
            print(ast_header)
            output_file.write(ast_header + "\n")
            print_ast(tu.cursor, output=output_file)  # Print AST to the file

        return {
            "success": len(diagnostics) == 0,
            "tu": tu,
            "diagnostics": diagnostics,
            "filepath": filepath
        }
    
def parse_multiple_cpp_files(
    filepaths,
    clang_args=None,
    check_only=False,
    verbose=False,
    show_ast=False,
    output=None
):
    """
    Parses multiple C++ source files and returns their parsing results.

    Args:
        filepaths (list[str]): List of C++ source file paths to be parsed.
        clang_args (list[str], optional): Shared Clang arguments for all files.
        check_only (bool): If True, only checks if parsing succeeds.
        verbose (bool): If True, prints diagnostics for each file.
        show_ast (bool): If True, prints the AST structure of each file.
        output (file-like, optional): If provided, output is also written here in addition to stdout.

    Returns:
        dict[str, dict]: Mapping of file path → parse result (same structure as parse_cpp_file)
    """
    # Check that all file paths are valid before processing
    for filepath in filepaths:
        if not os.path.exists(filepath):
            logger.error(f"File does not exist: {filepath}")
            return None

        if not os.path.isfile(filepath):
            logger.error(f"Invalid file path (directory?): {filepath}")
            return None

    results = {}
    total_files = len(filepaths)
    success_count = 0
    failure_count = 0
    start_time = time.time()

    # Create the 'outputs' directory if it doesn't exist
    output_dir = "outputs"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for idx, path in enumerate(filepaths, start=1):
        # Logging the start of each file parsing
        header = f"[{idx}/{total_files}] Parsing {path}"
        print("\n" + header)
        if output:
            output.write(header + "\n")

        try:
            # Set output path for each file's AST output
            ast_output_path = os.path.join(output_dir, f"{os.path.basename(path)}_ast.txt")

            # Parse the current file and pass the output file
            result = parse_cpp_file(
                filepath=path,
                clang_args=clang_args,
                check_only=check_only,
                verbose=verbose,
                show_ast=show_ast,
                output=open(ast_output_path, "w")  # Open output file for each file
            )
        except Exception as e:
            # Handle any exception during the parsing process
            logger.error(f"Error parsing file {path}: {str(e)}")
            result = {
                "success": False,
                "tu": None,
                "diagnostics": [f"Exception: {type(e).__name__}: {e}"],
                "filepath": path
            }

        results[path] = result

        # Log the result of each file
        status = "Success" if result["success"] else "Failed"
        print(f"→ {status}")
        if output:
            output.write(f"→ {status}\n")

        # Count successes and failures
        if result["success"]:
            success_count += 1
        else:
            failure_count += 1

    # Calculate total time taken
    end_time = time.time()
    duration = round(end_time - start_time, 2)

    # Log the summary of results
    summary = (
        f"\n=== Summary ===\n"
        f"Total files: {total_files}\n"
        f"Successes  : {success_count}\n"
        f"Failures   : {failure_count}\n"
        f"Elapsed time: {duration} seconds"
    )
    print(summary)
    if output:
        output.write(summary + "\n")

    return results

def print_ast(cursor, indent=0, max_depth=None, filter_kinds=None, output=None):
    """
    Recursively traverses and prints the AST (Abstract Syntax Tree) starting from the given Clang cursor.

    Args:
        cursor (clang.cindex.Cursor): The root AST node to traverse.
        indent (int): Indentation level (used for nested display).
        max_depth (int, optional): Maximum recursive depth to print. If None, no limit is enforced.
        filter_kinds (set[CursorKind], optional): If provided, only nodes matching these kinds are printed.
                                                  All nodes are still traversed to reach matching children.
        output (file-like, optional): If provided, output will be written here instead of stdout.

    Notes:
        - Nodes not in `filter_kinds` are skipped from display, but their children are still processed.
        - If `filter_kinds` is None or empty, all nodes are printed.
    """
    # Stop recursion if depth limit is reached
    if max_depth is not None and indent > max_depth:
        return

    # Decide whether to print this node
    should_print = not filter_kinds or cursor.kind in filter_kinds

    if should_print:
        location = cursor.location
        loc_str = f" [{location.file}:{location.line}]" if location.file else ""
        node_str = f"[{cursor.kind.name}] {cursor.spelling or '<anonymous>'}{loc_str}"
        line = "  " * indent + node_str
        if output:
            output.write(line + '\n')
        else:
            print(line)

    # Always recurse into children, even if this node isn't printed
    for child in cursor.get_children():
        print_ast(child, indent + 1, max_depth=max_depth, filter_kinds=filter_kinds, output=output)

def get_source_segment(node, file_cache=None):
    """
    Extract the source code segment corresponding to the given AST node.

    Args:
        node (clang.cindex.Cursor): AST node.
        file_cache (dict, optional): A cache to store file content for reuse.

    Returns:
        str: Source code snippet as a string.
    """
    try:
        extent = node.extent
        start = extent.start
        end = extent.end

        # Check if the start and end locations are in the same file
        if not (start.file and end.file and start.file.name == end.file.name):
            return ""

        file_path = start.file.name

        # Use file_cache to avoid reopening files
        if file_cache is None:
            file_cache = {}

        if file_path not in file_cache:
            with open(file_path, "r", encoding="utf-8") as f:
                file_cache[file_path] = f.readlines()

        lines = file_cache[file_path]

        # Adjust the indices (Clang uses 1-based indexing)
        snippet_lines = lines[start.line - 1:end.line]

        # Trim to the range (adjust start and end columns)
        snippet_lines[0] = snippet_lines[0][start.column - 1:]  # Trim start of first line
        snippet_lines[-1] = snippet_lines[-1][:end.column - 1]  # Trim end of last line

        return "".join(snippet_lines).strip()

    except Exception as e:
        # Log the error and return an empty string or specific error message
        logger.error(f"Error extracting source segment: {e}")
        return ""