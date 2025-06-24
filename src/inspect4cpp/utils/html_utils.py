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