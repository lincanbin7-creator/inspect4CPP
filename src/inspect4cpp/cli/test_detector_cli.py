import os
import json
import click

from inspect4cpp.analyzers.test_detector import detect_test_files
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command()
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True),
    metavar="PATH"
)
@click.option(
    "--no-content-check",
    is_flag=True,
    help="Skip content-based verification; use only naming and directory conventions."
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    metavar="JSON_FILE",
    help="Write detected test file list to JSON_FILE."
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    metavar="HTML_FILE",
    help="Write detected test file list as HTML report to HTML_FILE."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print JSON output to console."
)
def cli(path, no_content_check, output_json, output_html, pretty):
    """
    Detect C/C++ test files under PATH and output results in JSON or HTML format.

    PATH can be a single file or a directory; detection uses naming conventions
    (e.g., files in 'tests/' or names like 'test_*.cpp') and optional content
    scanning for known test framework includes.

    Examples:
      python -m inspect4cpp.cli.test_detector_cli src/ --output-json tests.json
      python -m inspect4cpp.cli.test_detector_cli tests/ --output-html tests.html --pretty
    """
    # Determine whether to perform content-based check
    content_check = not no_content_check

    click.echo(f"[INFO] Detecting test files in: {path}")
    test_files = detect_test_files(path, content_check=content_check)

    # Prepare JSON result
    result = {"test_files": test_files}

    # JSON output
    if output_json:
        os.makedirs(os.path.dirname(output_json) or '.', exist_ok=True)
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2 if pretty else None, ensure_ascii=False)
        click.echo(f"[INFO] JSON written to: {output_json}")
    else:
        click.echo(json.dumps(result, indent=2 if pretty else None, ensure_ascii=False))

    # HTML output
    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.echo(f"[INFO] HTML written to: {output_html}")

if __name__ == "__main__":
    cli()