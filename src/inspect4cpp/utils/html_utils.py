import os
from typing import Dict, Optional, Any
from json2html import json2html

def json_output_to_html(data: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Convert a JSON-compatible Python dictionary into a styled HTML page.
    Optionally writes the result to the specified file.

    Args:
        data (dict): The JSON data to convert (e.g. from metadata extraction).
        output_path (str, optional): If provided, the HTML content will be saved to this path.

    Returns:
        str: The full HTML string representation.
    """
    # Base HTML structure
    html_content = """<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Extraction Result</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 20px; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
    th { background-color: #f2f2f2; }
    h1 { color: #333; }
  </style>
</head>
<body>
  <h1>Extraction Result</h1>
"""
    # Convert JSON to HTML table
    html_content += json2html.convert(json=data)
    html_content += "\n</body>\n</html>"

    # Optionally write to file
    if output_path:
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_content)
        except Exception as e:
            raise RuntimeError(f"Failed to write HTML to '{output_path}': {e}")

    return html_content