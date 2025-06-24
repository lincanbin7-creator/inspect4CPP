import os
import json
import click
from clang.cindex import Index
from inspect4cpp.analyzers.call_graph_extractor import extract_call_graph
from inspect4cpp.utils.html_utils import json_output_to_html

@click.command(help="Extract function call graph from a C++ source file.")
@click.argument(
    "path",
    type=click.Path(exists=True, dir_okay=False, file_okay=True),
    metavar="FILE"
)
@click.option(
    "-a", "--clang-arg",
    multiple=True,
    metavar="FLAG",
    help="Additional Clang arguments (e.g. -std=c++17, -Iinclude). Can be repeated."
)
@click.option(
    "--output-json",
    type=click.Path(),
    metavar="JSON_FILE",
    help="Write call graph to this file in JSON format."
)
@click.option(
    "--output-html",
    type=click.Path(),
    metavar="HTML_FILE",
    help="Write call graph to this file in HTML format."
)
@click.option(
    "--pretty",
    is_flag=True,
    help="Pretty-print the JSON output."
)
def cli(path, clang_arg, output_json, output_html, pretty):
    """
    CLI tool to extract a call graph from a C++ file.

    The call graph maps function names to the functions they invoke.

    Examples:
    \b
    # Print to terminal
    python -m inspect4cpp.cli.call_graph_extractor_cli file.cpp --pretty

    # Export to JSON and HTML
    python -m inspect4cpp.cli.call_graph_extractor_cli file.cpp --output-json graph.json --output-html graph.html
    """
    index = Index.create()
    args = list(clang_arg) if clang_arg else ["-std=c++17"]

    click.echo(f"[INFO] Parsing file: {path}")
    tu = index.parse(path, args=args)
    graph = extract_call_graph(tu.cursor)

    # JSON output
    if output_json:
        os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(graph, f, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON saved to: {output_json}", fg="green")
    else:
        click.echo(json.dumps(graph, indent=2 if pretty else None, ensure_ascii=False))

    # HTML output
    if output_html:
        json_output_to_html(graph, output_path=output_html)
        click.secho(f"[INFO] HTML saved to: {output_html}", fg="green")

if __name__ == "__main__":
    cli()