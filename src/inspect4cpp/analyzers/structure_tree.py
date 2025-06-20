import os

def build_directory_tree(path, ignore_hidden=True, allowed_exts=(".cpp", ".h", ".hpp", ".c", ".cc")):
    """
    Recursively build the directory tree rooted at `path`, filtering to show only C++ source files.

    Args:
        path (str): Root directory path
        ignore_hidden (bool): Whether to skip hidden files/folders (starting with .)
        allowed_exts (tuple): Allowed file extensions

    Returns:
        dict: Directory tree with nested files/folders
    """
    def is_valid(filename):
        return filename.endswith(allowed_exts) or os.path.isdir(os.path.join(path, filename))

    tree = {"name": os.path.basename(path), "type": "directory", "children": []}

    try:
        entries = sorted(os.listdir(path))
    except Exception as e:
        return {"name": os.path.basename(path), "error": str(e), "children": []}

    for entry in entries:
        if ignore_hidden and entry.startswith("."):
            continue

        full_path = os.path.join(path, entry)
        if os.path.isdir(full_path):
            subtree = build_directory_tree(full_path, ignore_hidden, allowed_exts)
            tree["children"].append(subtree)
        elif is_valid(entry):
            tree["children"].append({
                "name": entry,
                "type": "file"
            })

    return tree