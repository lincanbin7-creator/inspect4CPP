import os
import json
import click
from clang.cindex import Index
from inspect4cpp.analyzers.main_detector import detect_main_functions
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command()
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True)
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    help="Path to save JSON output."
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    help="Path to save HTML output."
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON to console."
)
def cli(path, output_json, output_html, pretty):
    """
    Analyze a C/C++ project or file PATH to detect `main` functions.
    """
    click.echo(f"[INFO] Scanning for main functions in: {path}")
    result = detect_main_functions(path)

    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None)
        click.echo(f"[INFO] JSON output written to: {output_json}")

    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.echo(f"[INFO] HTML output written to: {output_html}")

    if pretty or not output_json:
        click.echo(json.dumps(result, indent=2 if pretty else None))

if __name__ == "__main__":
    cli()