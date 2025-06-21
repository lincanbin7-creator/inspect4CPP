import os
from typing import List, Tuple

def collect_all_files(
    root_dir: str,
    extensions: Tuple[str, ...] = (".cpp", ".hpp", ".h", ".cxx", ".cc", ".c")
) -> List[str]:
    """
    Recursively collect all C/C++ source and header files under the given root directory.

    Args:
        root_dir (str): Path to the root directory of the project.
        extensions (tuple): File extensions to include (default includes common C/C++ extensions).

    Returns:
        List[str]: A list of absolute file paths matching the given extensions.

    Raises:
        ValueError: If the directory does not exist or contains no matching files.
    """
    if not os.path.isdir(root_dir):
        raise ValueError(f"Directory not found: {root_dir}")

    collected_files = []

    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith(extensions):
                full_path = os.path.join(dirpath, filename)
                collected_files.append(os.path.abspath(full_path))

    if not collected_files:
        raise ValueError(f"No matching files found in: {root_dir}")

    return collected_files