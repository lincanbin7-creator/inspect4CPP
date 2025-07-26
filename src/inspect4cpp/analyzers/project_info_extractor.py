"""
project_info_extractor.py
================================================================================

This module provides utility functions to extract high-level metadata from a
C++ (or general software) project directory or a GitHub repository. It supports
both local filesystem paths and remote GitHub URLs.

Features
--------
- Detects and reads README files in common formats (Markdown, reStructuredText, plain text)
- Identifies license files and heuristically classifies license types (MIT, Apache-2.0, GPL)
- Optionally fetches README and LICENSE remotely from GitHub repositories
- Queries GitHub API for repository star count

Supported Inputs
----------------
- Local project root path (e.g., `/home/user/myproject`)
- GitHub repository URL (e.g., `https://github.com/user/repo`)

Returned Metadata Format
------------------------
Returns a dictionary:
    {
        "readme": str,              # Contents of README file (or empty string)
        "license": {                # License info
            "type": str,            # License type (e.g., MIT, GPL, Apache-2.0, Unknown)
            "text": str             # Full license text (or empty string)
        },
        "stars": int                # GitHub star count (-1 if unavailable)
    }
"""

import os
import requests
from urllib.parse import urlparse


def extract_readme(project_path: str) -> str:
    """
    Recursively search for README file in the given directory.

    Priority is given to common README variants:
    - README.md, README.rst, README.txt, README

    Parameters:
        project_path (str): Root path of the local project

    Returns:
        str: Content of the README file, or empty string if not found
    """
    readme_names = ["README.md", "README.rst", "README.txt", "README"]
    for root, _, files in os.walk(project_path):
        for file in files:
            if file.lower() in [n.lower() for n in readme_names]:
                full_path = os.path.join(root, file)
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        return f.read().strip()
                except Exception:
                    continue
    return ""


def extract_license(project_path: str) -> dict:
    """
    Recursively search for LICENSE file in the given directory.

    Attempts to detect common license types:
    - MIT, Apache-2.0, GPL

    Parameters:
        project_path (str): Root path of the local project

    Returns:
        dict: {
            "type": License identifier string (or "Not found"),
            "text": Raw content of the license (or "")
        }
    """
    license_names = ["LICENSE", "LICENSE.txt", "LICENSE.md"]
    for root, _, files in os.walk(project_path):
        for file in files:
            if file.lower() in [n.lower() for n in license_names]:
                full_path = os.path.join(root, file)
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                    if "MIT License" in content:
                        license_type = "MIT"
                    elif "Apache License" in content:
                        license_type = "Apache-2.0"
                    elif "GNU General Public License" in content:
                        license_type = "GPL"
                    else:
                        license_type = "Unknown"
                    return {"type": license_type, "text": content}
                except Exception:
                    continue
    return {"type": "Not found", "text": ""}


def extract_github_stars(github_url: str) -> int:
    """
    Query GitHub API for star count of a repository.

    Parameters:
        github_url (str): GitHub repo URL (e.g., https://github.com/user/repo)

    Returns:
        int: Number of stars, or -1 if unavailable
    """
    try:
        parts = github_url.rstrip("/").split("/")
        owner, repo = parts[-2], parts[-1]
        api_url = f"https://api.github.com/repos/{owner}/{repo}"
        response = requests.get(api_url, timeout=5)
        if response.ok:
            return response.json().get("stargazers_count", -1)
    except Exception:
        pass
    return -1


def extract_remote_readme_license(github_url: str) -> tuple[str, dict]:
    """
    Attempt to download README and LICENSE files from a GitHub repo.

    Tries both "main" and "master" branches.

    Parameters:
        github_url (str): GitHub repo URL

    Returns:
        tuple:
            - str: README content
            - dict: license { "type": ..., "text": ... }
    """
    readme_content = ""
    license_result = {"type": "Unavailable", "text": ""}

    try:
        parsed = urlparse(github_url)
        parts = parsed.path.strip("/").split("/")
        owner, repo = parts[0], parts[1]
    except Exception:
        return readme_content, license_result

    # Try to fetch README from common branches
    for branch in ["main", "master"]:
        readme_url = (
            f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/README.md"
        )
        try:
            r = requests.get(readme_url)
            if r.status_code == 200:
                readme_content = r.text.strip()
                break
        except Exception:
            continue

    # Try to fetch LICENSE from common branches
    for branch in ["main", "master"]:
        license_url = (
            f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/LICENSE"
        )
        try:
            r = requests.get(license_url)
            if r.status_code == 200:
                license_text = r.text.strip()
                if "MIT" in license_text:
                    license_type = "MIT"
                elif "Apache" in license_text:
                    license_type = "Apache-2.0"
                elif "GPL" in license_text:
                    license_type = "GPL"
                else:
                    license_type = "Unknown"
                license_result = {"type": license_type, "text": license_text}
                break
        except Exception:
            continue

    return readme_content, license_result


def extract_project_info(path_or_url: str) -> dict:
    """
    Unified interface to extract project info from either:
    - a local project directory
    - a GitHub repository URL

    Parameters:
        path_or_url (str): Local path or GitHub repo URL

    Returns:
        dict: {
            "readme": str,
            "license": { "type": ..., "text": ... },
            "stars": int
        }
    """
    if path_or_url.startswith("http"):
        readme, license_obj = extract_remote_readme_license(path_or_url)
        stars = extract_github_stars(path_or_url)
        return {"readme": readme, "license": license_obj, "stars": stars}
    else:
        return {
            "readme": extract_readme(path_or_url),
            "license": extract_license(path_or_url),
            "stars": -1,
        }
