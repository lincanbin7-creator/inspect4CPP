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
    # Wrap the table with a header for basic context
    html_content = "<!DOCTYPE html>\n<html>\n<head>\n<title>Extraction Result</title>\n"
    html_content += "<meta charset='UTF-8'>\n</head>\n<body>\n"
    html_content += "<h1>Extraction Result</h1>\n"
    html_content += json2html.convert(json=data)
    html_content += "\n</body>\n</html>"

    # Save HTML file if path is provided
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    return html_content