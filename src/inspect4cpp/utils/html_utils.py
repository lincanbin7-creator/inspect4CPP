import os
from typing import Dict, Optional, Any
from json2html import json2html
import markdown

def render_markdown_to_html(md_text: str) -> str:
    """Convert markdown text to HTML."""
    return markdown.markdown(md_text, extensions=["extra", "tables"])


def json_output_to_html(data: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Convert structured JSON output into an HTML report and optionally save it.

    Special handling:
    - If "readme" key exists and is a string, it will be rendered from Markdown.
    - If "license" or "text" key exists, it will be rendered in a <pre> block.
    - The rest is rendered using json2html.
    """
    html_parts = [
        "<!DOCTYPE html>",
        "<html>",
        "<head>",
        "<meta charset='UTF-8'>",
        "<title>Extraction Result</title>",
        "<style>body{font-family:Arial, sans-serif;padding:20px;} pre{background:#f4f4f4;padding:1em;} h2{color:#2a5d9f;}</style>",
        "</head>",
        "<body>",
        "<h1>Extraction Result</h1>"
    ]

    # Special rendering for README (markdown)
    if "readme" in data and isinstance(data["readme"], str):
        html_parts.append("<h2>README</h2>")
        readme_html = render_markdown_to_html(data["readme"])
        html_parts.append(f"<div>{readme_html}</div>")

    # Special rendering for LICENSE
    if "license" in data and isinstance(data["license"], dict):
        html_parts.append("<h2>License</h2>")
        license_type = data["license"].get("type", "Unknown")
        license_text = data["license"].get("text", "")
        html_parts.append(f"<p><strong>Type:</strong> {license_type}</p>")
        html_parts.append(f"<pre>{license_text}</pre>")

    # Other fields
    for key, value in data.items():
        if key in {"readme", "license"}:
            continue
        html_parts.append(f"<h2>{key.capitalize()}</h2>")
        html_parts.append(json2html.convert(json=value))

    html_parts.append("</body></html>")
    html_content = "\n".join(html_parts)

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    return html_content