import os
import json
import click
from inspect4cpp.analyzers.body_detector import extract_function_body_features
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command()
@click.argument(
    "path",
    type=click.Path(exists=True, readable=True),
)
@click.option(
    "--output-json",
    type=click.Path(writable=True),
    help="Path to save JSON output.",
)
@click.option(
    "--output-html",
    type=click.Path(writable=True),
    help="Path to save HTML output.",
)
@click.option(
    "--pretty",
    is_flag=True,
    default=False,
    help="Pretty-print JSON output.",
)
def cli(path, output_json, output_html, pretty):
    """
    Extract non-main function metadata from C/C++ project files.

    This CLI analyzes all C/C++ source files under the specified PATH
    and extracts metadata for all top-level function declarations 
    except for the 'main()' function.

    The output includes:
    - Function name
    - Return type
    - Parameter types and names
    - Location (line and column)
    - Source code segment (if available)

    Options:
        --output-json     Save structured JSON output to a file
        --output-html     Render the results as an HTML report
        --pretty          Enable pretty-printing of JSON to console
    """
    click.echo(f"[INFO] Analyzing non-main functions in: {path}")

    result = extract_function_body_features(path)

    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2 if pretty else None)
        click.echo(f"[INFO] JSON written to: {output_json}")

    if output_html:
        json_output_to_html(result, output_path=output_html)
        click.echo(f"[INFO] HTML written to: {output_html}")

    if pretty or not output_json:
        click.echo(json.dumps(result, indent=2 if pretty else None))

if __name__ == "__main__":
    cli()