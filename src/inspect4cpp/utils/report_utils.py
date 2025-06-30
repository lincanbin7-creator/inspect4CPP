def print_summary(json_dict):
    """
    Print a summary of the C++ project analysis, including total folders, files,
    classes, functions, and includes (dependencies).

    Args:
        json_dict (dict): The structured analysis result from all processed files.
    """

    folders = 0
    files = 0
    includes = 0
    functions = 0
    classes = 0

    for key, value in json_dict.items():
        if "/" in key or "\\" in key:  # Count subfolders
            folders += 1

        if isinstance(value, list):
            for item in value:
                files += 1

                # Includes (like #include <...>)
                if "includes" in item and isinstance(item["includes"], list):
                    includes += len(item["includes"])

                # Functions (global or member)
                if "functions" in item and isinstance(item["functions"], list):
                    functions += len(item["functions"])

                # Classes or structs
                if "classes" in item and isinstance(item["classes"], list):
                    classes += len(item["classes"])

    print("C++ Project Summary")
    print("-----------------------")
    print(f"Total folders processed     : {folders}")
    print(f"Total source/header files   : {files}")
    print(f"Total classes/structs found : {classes}")
    print(f"Total functions found       : {functions}")
    print(f"Total includes parsed       : {includes}")