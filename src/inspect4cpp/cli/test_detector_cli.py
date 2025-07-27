"""
test_detector_cli.py

Command-line interface to detect C/C++ test files in a project directory or single file.

This tool analyzes source files to identify test-related files and their frameworks,
leveraging inspect4cpp.analyzers.test_detector.detect_tests_in_project.

Output can be printed to the console, or saved as JSON and/or HTML.

Usage Examples:
  # Pretty-print detection results to console
  python -m inspect4cpp.cli.test_detector_cli ./src --pretty

  # Save JSON and HTML to default 'outputs/' directory
  python -m inspect4cpp.cli.test_detector_cli ./src --output-json --output-html

  # Analyze a single file and save to custom folder
  python -m inspect4cpp.cli.test_detector_cli ./tests/foo_test.cpp \
      --output-json --output-html --out-dir reports
"""

import os
import json
import click

from inspect4cpp.analyzers.test_detector import detect_tests_in_project
from inspect4cpp.utils.html_utils import json_output_to_html


@click.command(help="Detect C/C++ test files and infer test frameworks.")
@click.argument("path", type=click.Path(exists=True, readable=True), metavar="PATH")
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
def cli(path, output_json, output_html, pretty, out_dir):
    """
    Main entry point for test_detector CLI.

    - Determines if PATH is a file or directory.
    - Runs test detection on the project (or parent directory for a file).
    - Filters to the single file in file-mode.
    - Outputs results in JSON and/or HTML, or prints to console.
    """
    # Determine mode
    is_dir = os.path.isdir(path)
    if is_dir:
        project_root = path
        click.echo(f"[INFO] Directory mode: scanning {project_root}")
    else:
        project_root = os.path.dirname(path) or "."
        click.echo(
            f"[INFO] File mode: scanning project dir {project_root} (will filter for {path})"
        )

    # 1) Detect tests
    try:
        all_results = detect_tests_in_project(project_root)
    except Exception as e:
        click.secho(f"[ERROR] Failed to detect tests: {e}", fg="red")
        raise click.Abort()

    # 2) If file-mode, filter to just that one file
    if not is_dir:
        rel = os.path.relpath(path, start=project_root)
        filtered = {
            "test_files": [],
            "framework": None,
            "detected_macros": [],
            "files_detail": [],
            "framework_summary": {},
        }
        # filter test_files list
        if rel in all_results.get("test_files", []):
            filtered["test_files"] = [rel]
        # filter files_detail
        for entry in all_results.get("files_detail", []):
            if entry.get("path") == rel:
                filtered["files_detail"].append(entry)
                # collect macros
                for m in entry.get("macros", []):
                    if m not in filtered["detected_macros"]:
                        filtered["detected_macros"].append(m)
                # count frameworks
                for fw in entry.get("frameworks", []):
                    filtered["framework_summary"][fw] = (
                        filtered["framework_summary"].get(fw, 0) + 1
                    )
        # pick dominant framework
        if filtered["framework_summary"]:
            filtered["framework"] = max(
                filtered["framework_summary"], key=filtered["framework_summary"].get
            )
        results = filtered
    else:
        results = all_results

    # 3) Prepare output directory
    if output_json or output_html:
        os.makedirs(out_dir, exist_ok=True)

    # 4) JSON report handling
    if output_json:
        if is_dir:
            json_fname = "tests.json"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            json_fname = f"{base}_tests.json"
        json_path = os.path.join(out_dir, json_fname)
        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(results, jf, indent=2 if pretty else None, ensure_ascii=False)
        click.secho(f"[INFO] JSON written to: {json_path}", fg="green")

    # 5) HTML report handling
    if output_html:
        if is_dir:
            html_fname = "tests.html"
        else:
            base = os.path.splitext(os.path.basename(path))[0]
            html_fname = f"{base}_tests.html"
        html_path = os.path.join(out_dir, html_fname)
        json_output_to_html(results, output_path=html_path)
        click.secho(f"[INFO] HTML written to: {html_path}", fg="green")

    # 6) Console output: print JSON when no file outputs or when --pretty
    if pretty or (not output_json and not output_html):
        click.echo(
            json.dumps(results, indent=2 if pretty else None, ensure_ascii=False)
        )


if __name__ == "__main__":
    cli()
