"""
project_info_extractor.py

Extract high-level project information from a local directory or GitHub repository,
including README content, license details, and (optionally) GitHub star count.
"""

import os
import requests
from urllib.parse import urlparse

def extract_readme(project_path: str) -> str:
    readme_names = ["README.md", "README.rst", "README.txt", "README"]
    for name in readme_names:
        for file in os.listdir(project_path):
            if file.lower() == name.lower():
                full_path = os.path.join(project_path, file)
                with open(full_path, "r", encoding="utf-8") as f:
                    return f.read().strip()
    return ""

def extract_license(project_path: str) -> dict:
    license_names = ["LICENSE", "LICENSE.txt", "LICENSE.md"]
    for name in license_names:
        for file in os.listdir(project_path):
            if file.lower() == name.lower():
                full_path = os.path.join(project_path, file)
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
    return {"type": "Not found", "text": ""}

def extract_github_stars(github_url: str) -> int:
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
    readme_content = ""
    license_result = {"type": "Unavailable", "text": ""}

    try:
        parsed = urlparse(github_url)
        parts = parsed.path.strip("/").split("/")
        owner, repo = parts[0], parts[1]
    except Exception:
        return readme_content, license_result

    for branch in ["main", "master"]:
        # Try README
        readme_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/README.md"
        r = requests.get(readme_url)
        if r.status_code == 200:
            readme_content = r.text.strip()
            break

    for branch in ["main", "master"]:
        license_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/LICENSE"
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

    return readme_content, license_result

def extract_project_info(path_or_url: str) -> dict:
    """
    Extract a summary of project-level information.

    Parameters:
        path_or_url (str): Path to a local project OR GitHub repo URL

    Returns:
        dict: {
            "readme": str,
            "license": { "type": ..., "text": ... },
            "stars": int (or -1 if N/A)
        }
    """
    if path_or_url.startswith("http"):
        readme, license_obj = extract_remote_readme_license(path_or_url)
        stars = extract_github_stars(path_or_url)
        return {
            "readme": readme,
            "license": license_obj,
            "stars": stars
        }
    else:
        return {
            "readme": extract_readme(path_or_url),
            "license": extract_license(path_or_url),
            "stars": -1
        }