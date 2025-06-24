import os
from typing import Dict, Optional, Any
from json2html import json2html

def json_output_to_html(data: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Convert structured JSON data to HTML. Special formatting is applied to keys like
    'readme', 'license', and 'stars' to improve readability (e.g., displaying text in <pre> blocks).
    
    Args:
        data (dict): JSON-compatible dictionary (from extractor output).
        output_path (str, optional): If provided, HTML will be written to this path.

    Returns:
        str: Generated HTML string.
    """
    html_content = (
        "<!DOCTYPE html>\n<html>\n<head>\n"
        "<meta charset='UTF-8'>\n"
        "<title>Extraction Result</title>\n"
        "</head>\n<body>\n"
        "<h1>Extraction Result</h1>\n"
    )

    # If it's project-level metadata, show readme/license separately
    if "readme" in data or "license" in data or "stars" in data:
        if "readme" in data:
            html_content += "<h2>README</h2>\n<pre>" + data["readme"] + "</pre>\n"

        if "license" in data:
            license_type = data["license"].get("type", "Unknown")
            license_text = data["license"].get("text", "")
            html_content += f"<h2>License ({license_type})</h2>\n<pre>{license_text}</pre>\n"

        if "stars" in data:
            html_content += f"<h2>Stars</h2>\n<p>{data['stars']}</p>\n"

        # Also show raw structure
        html_content += "<h2>Raw JSON Structure</h2>\n"
        html_content += json2html.convert(json=data)
    else:
        # Default rendering
        html_content += json2html.convert(json=data)

    html_content += "\n</body>\n</html>"

    if output_path:
        # Handle case when output_path has no directory component
        dir_name = os.path.dirname(output_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    return html_content