import os
import json
import click

from inspect4cpp.analyzers.project_info_extractor import extract_project_info
from inspect4cpp.utils.html_utils import render_project_info_html


@click.command(help="Extract project-level metadata (README, license, stars) from local or GitHub repo.")
@click.argument("source", type=str, metavar="PATH_OR_URL")
@click.option("--output-json", type=click.Path(), help="Write output as JSON to this path.")
@click.option("--output-html", type=click.Path(), help="Write output as HTML to this path.")
@click.option("--pretty", is_flag=True, help="Pretty-print JSON output.")
def cli(source, output_json, output_html, pretty):
    """
    Extracts metadata from a project directory or GitHub repository URL.

    Includes:
    - README contents
    - License type and text
    - GitHub stars (for remote repositories)
    """
    click.echo(f"[INFO] Extracting project info from: {source}")
    result = extract_project_info(source)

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