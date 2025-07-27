"""
project_info_extractor_cli.py

Command-line interface for extracting high-level metadata from a local project or GitHub repository.

Supports the following metadata extraction:
- README contents (plain text or Markdown)
- License information (license name and content)
- GitHub stars (if remote repository is hosted on GitHub)

Output formats:
- JSON (machine-readable)
- HTML (for report viewing)

Usage Examples:
  # Print metadata to console
  python -m inspect4cpp.cli.project_info_extractor_cli ./myproject --pretty

  # From GitHub URL and save to files
  python -m inspect4cpp.cli.project_info_extractor_cli https://github.com/user/repo --output-json out/info.json --output-html out/info.html
"""

import os
import json
import click

from inspect4cpp.analyzers.project_info_extractor import extract_project_info
from inspect4cpp.utils.html_utils import render_project_info_html

@click.command(help="Extract project-level metadata (README, license, stars) from local or GitHub repo.")
@click.argument("source", type=str, metavar="PATH_OR_URL")
@click.option(
    "--output-json",
    type=click.Path(),
    help="Write output as JSON to this path."
)
@click.option(
    "--output-html",
    type=click.Path(),
    help="Write output as HTML to this path."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print JSON output to console or file."
)
def cli(source, output_json, output_html, pretty):
    """
    Extract metadata from a local project directory or a remote GitHub repository.

    Options:
        --output-json   Save structured result to a JSON file
        --output-html   Save HTML-formatted report
        --pretty        Format JSON output with indentation

    If no output path is specified, JSON will be printed to stdout.
    """
    click.echo(f"[INFO] Extracting project info from: {source}")

    try:
        result = extract_project_info(source)
    except Exception as e:
        click.secho(f"[ERROR] Failed to extract project info: {e}", fg="red")
        return

    # Output JSON
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {output_json}", fg="green")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # Output HTML
    if output_html:
        os.makedirs(os.path.dirname(output_html) or ".", exist_ok=True)
        html = render_project_info_html(result)
        with open(output_html, "w", encoding="utf-8") as f:
            f.write(html)
        click.secho(f"[INFO] HTML report saved to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()
