"""
html_utils.py

Utility functions for exporting structured analysis results (e.g., JSON metadata,
call graphs, project summaries) to HTML format.

Features
--------
- Convert any JSON-compatible data structure into HTML tables using `json2html`
- Render call graphs with custom headers ("Caller", "Callee(s)")
- Render project-level information (README, license, stars) with basic styling
- Optionally save all HTML output to disk

Dependencies
------------
- json2html
- markdown

Functions
---------
- json_output_to_html: Convert generic JSON data to a styled HTML table.
- json_output_to_html_with_titles: Render call graph dictionaries with table headers.
- render_project_info_html: Generate a styled HTML report for project-level metadata.
"""

import os
from typing import Dict, Optional, Any
from json2html import json2html
import markdown


def json_output_to_html(data: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Convert any structured JSON output to an HTML table and optionally save to file.

    This is a general-purpose HTML exporter for structured data produced by modules like
    function_extractor, class_extractor, or dependencies_extractor.

    Args:
        data (dict): JSON-compatible dictionary (from extractor output).
        output_path (str, optional): If provided, the HTML will be written to this file path.

    Returns:
        str: The generated HTML string.
    """
    html_content = (
        "<!DOCTYPE html>\n<html>\n<head>\n"
        "<meta charset='UTF-8'>\n"
        "</head>\n<body>\n"
        f"{json2html.convert(json=data)}\n"
        "</body>\n</html>"
    )

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    return html_content


def json_output_to_html_with_titles(
    data: Dict[str, Any], output_path: Optional[str] = None
) -> str:
    """
    Convert a call graph dictionary to an HTML table with column titles ("Caller" and "Callee(s)"),
    using json2html for formatting and matching the original HTML style.

    Args:
        data (dict): A dict like {caller: [callee1, callee2, ...]}.
        output_path (str, optional): If provided, the HTML will be written to this file path.

    Returns:
        str: The generated HTML string with a header row.
    """
    # Generate initial HTML from json
    raw_html = json2html.convert(json=data)

    # Inject custom header: <th>Caller</th><th>Callee(s)</th>
    # Replace only the first <table border="1"> with a version that includes thead
    if "<table border=" in raw_html:
        raw_html = raw_html.replace(
            '<table border="1">',
            (
                '<table border="1">\n'
                "<thead><tr><th>Caller</th><th>Callee(s)</th></tr></thead>"
            ),
            1,
        )

    html_content = (
        "<!DOCTYPE html>\n<html>\n<head>\n"
        "<meta charset='UTF-8'>\n"
        "</head>\n<body>\n"
        f"{raw_html}\n"
        "</body>\n</html>"
    )

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    return html_content


def render_project_info_html(
    info: Dict[str, any], output_path: Optional[str] = None
) -> str:
    """
    Generate an HTML report for project-level metadata, including README, license, and stars.

    Args:
        info (dict): Project info dictionary with keys like "readme", "license", "stars".
        output_path (str, optional): If provided, the HTML will be saved to this path.

    Returns:
        str: The generated HTML content.
    """
    html = [
        "<!DOCTYPE html>",
        "<html>",
        "<head>",
        "<meta charset='UTF-8'>",
        "<title>Project Info</title>",
        "<style>body{font-family:Arial,sans-serif;padding:20px;} pre{background:#f9f9f9;padding:1em;} h2{color:#2a5d9f;}</style>",
        "</head>",
        "<body>",
        "<h1>Project Information</h1>",
    ]

    # README section (markdown rendered)
    readme = info.get("readme", "").strip()
    if readme:
        html.append("<h2>README</h2>")
        html.append(
            f"<div>{markdown.markdown(readme, extensions=['extra', 'tables'])}</div>"
        )

    # License section
    license_info = info.get("license", {})
    license_type = license_info.get("type", "Unavailable")
    license_text = license_info.get("text", "").strip()
    html.append("<h2>License</h2>")
    html.append(f"<p><strong>Type:</strong> {license_type}</p>")
    if license_text:
        html.append(f"<pre>{license_text}</pre>")

    # Stars section
    stars = info.get("stars", -1)
    if stars >= 0:
        html.append("<h2>Stars</h2>")
        html.append(f"<p>{stars} ⭐</p>")

    html.append("</body></html>")
    html_output = "\n".join(html)

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_output)

    return html_output
