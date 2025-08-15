import os
from inspect4cpp.analyzers.project_info_extractor import (
    extract_readme,
    extract_license,
    extract_project_info,
)

# Path to the test fixture directory containing sample README and LICENSE
TEST_DIR = os.path.join(
    os.path.dirname(__file__), "test_files", "test_project_info_extractor"
)


def test_extract_readme():
    """
    Unit test for extract_readme().

    Objective:
        Ensure the function correctly locates and reads the content of a README file
        in a given local project directory.

    Validates:
        - The README content includes expected project title or description.
        - Case-insensitive filename matching (e.g., README.md, readme.MD, etc.).

    Assertions:
        - 'Test Project' string is found in the readme content.
        - A representative phrase is present to confirm correct content extraction.
    """
    readme = extract_readme(TEST_DIR)
    assert "Test Project" in readme
    assert "verify project_info_extractor" in readme


def test_extract_license():
    """
    Unit test for extract_license().

    Objective:
        Verify that the license extractor can correctly identify and categorize
        the license type (e.g., MIT) and extract its full content.

    Validates:
        - File name case-insensitivity and multiple supported extensions (.txt, .md).
        - Detection of license type based on license keywords.

    Assertions:
        - The license is classified as 'MIT'.
        - The license text contains 'MIT License'.
    """
    license_info = extract_license(TEST_DIR)
    assert license_info["type"] == "MIT"
    assert "MIT License" in license_info["text"]


def test_extract_project_info_local():
    """
    Integration test for extract_project_info() on a local path.

    Objective:
        Ensure the function returns a complete summary of project-level metadata
        from a local directory, including README, license, and GitHub stars (if any).

    Validates:
        - The returned dictionary contains a README string with expected content.
        - License information is correctly structured and typed.
        - For local projects, the GitHub stars field defaults to -1.

    Assertions:
        - 'Test Project' appears in the README section.
        - The license is recognized as 'MIT'.
        - GitHub stars are set to -1 (since this is a local folder).
    """
    info = extract_project_info(TEST_DIR)
    assert "Test Project" in info["readme"]
    assert info["license"]["type"] == "MIT"
    assert info["stars"] == -1  # Local project does not include GitHub star count
