"""
project_info_extractor_cli.py

Command-line interface for extracting high-level metadata from a local project or GitHub repository.

Supports:
- README contents (plain text or Markdown)
- License information (license name and content)
- GitHub stars (if remote repository is hosted on GitHub)

Output can be printed to the console or saved as JSON and/or HTML.

Usage Examples:
  # Pretty-print metadata to console
  python -m inspect4cpp.cli.project_info_extractor_cli ./myproject --pretty

  # From GitHub URL and save to default 'outputs/' directory
  python -m inspect4cpp.cli.project_info_extractor_cli https://github.com/user/repo \
      --output-json --output-html

  # Save to custom folder 'reports'
  python -m inspect4cpp.cli.project_info_extractor_cli ./myproject \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click
import urllib.parse

from inspect4cpp.analyzers.project_info_extractor import extract_project_info
from inspect4cpp.utils.html_utils import render_project_info_html


@click.command(
    help="Extract project-level metadata (README, license, stars) from local or GitHub repo."
)
@click.argument("source", type=str, metavar="PATH_OR_URL")
@click.option(
    "--output-json", is_flag=True, help="Save JSON report to the output directory."
)
@click.option(
    "--output-html",
    is_flag=True,
    help="Save HTML report (generated from JSON) to the output directory.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON result to stdout or file with indentation.",
)
@click.option(
    "--out-dir",
    type=click.Path(),
    default="outputs",
    show_default=True,
    help="Directory to write JSON/HTML outputs when file flags are used.",
)
def cli(source, output_json, output_html, pretty, out_dir):
    """
    Main entry point for project_info_extractor CLI.

    - Accepts a local path or GitHub URL.
    - Extracts README, license, and star count.
    - Outputs combined metadata.
    - Can save JSON/HTML or print to console.
    """
    click.echo(f"[INFO] Extracting project info from: {source}")

    # 1) Extract metadata
    try:
        result = extract_project_info(source)
    except Exception as e:
        click.secho(f"[ERROR] Failed to extract project info: {e}", fg="red")
        raise click.Abort()

    # 2) Prepare output directory if writing files
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 3) Derive base name for output files
    if source.startswith(("http://", "https://")):
        path = urllib.parse.urlparse(source).path
        base = os.path.basename(path.rstrip("/"))
    else:
        base = os.path.basename(os.path.normpath(source))

    # 4) JSON report handling
    if output_json:
        json_fname = f"{base}_info.json"
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(result, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 5) HTML report handling
    if output_html:
        html_fname = f"{base}_info.html"
        html_path = os.path.join(out_dir, html_fname)
        html = render_project_info_html(result)
        with open(html_path, "w", encoding="utf-8") as hf:
            hf.write(html)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 6) Console output: print JSON when no file outputs or when --pretty
    if pretty or (not output_json and not output_html):
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))


if __name__ == "__main__":
    cli()
