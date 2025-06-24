import os
from typing import Dict, Optional, Any
from json2html import json2html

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
        "<title>Extraction Result</title>\n"
        "</head>\n<body>\n"
        "<h1>Extraction Result</h1>\n"
        f"{json2html.convert(json=data)}\n"
        "</body>\n</html>"
    )

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    return html_content


def render_project_info_html(project_info: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Render project-level metadata (README, license, stars) into a clean, readable HTML page.

    Args:
        project_info (dict): Dictionary containing 'readme', 'license', and 'stars' keys.
        output_path (str, optional): File path to save the HTML output.

    Returns:
        str: The generated HTML string.
    """
    readme = project_info.get("readme", "")
    license_obj = project_info.get("license", {})
    stars = project_info.get("stars", -1)
    license_type = license_obj.get("type", "Unknown")
    license_text = license_obj.get("text", "")

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Project Info</title>
  <style>
    body {{ font-family: sans-serif; line-height: 1.6; margin: 2em; }}
    pre {{ background: #f4f4f4; padding: 1em; overflow-x: auto; white-space: pre-wrap; }}
    .section {{ margin-bottom: 2em; }}
    h2 {{ color: #2c3e50; }}
  </style>
</head>
<body>

  <h1>Project Overview</h1>

  <div class="section">
    <h2>Stars</h2>
    <p><strong>{stars if stars >= 0 else 'N/A'}</strong> GitHub stars</p>
  </div>

  <div class="section">
    <h2>README</h2>
    <pre>{readme}</pre>
  </div>

  <div class="section">
    <h2>License ({license_type})</h2>
    <pre>{license_text}</pre>
  </div>

</body>
</html>"""

    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

    return html