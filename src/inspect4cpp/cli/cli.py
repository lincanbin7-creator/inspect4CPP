"""
cli.py

inspect4cpp: Unified Command-Line Interface for C++ Static Analysis

This script defines the main CLI entry point for the `inspect4cpp` toolkit,
providing structured access to various static analysis modules designed for
C++ codebases.

Features:
- AST parsing and inspection
- Metadata extraction (functions, classes, etc.)
- Dependency tracing
- Build file parsing (CMake/Makefile)
- Doxygen documentation parsing
- Function call graph generation
- Main function and body detection
- Inline comment extraction
- Project-level metadata extraction (README, license, stars)
- Software type classification
- Test file detection
- Directory structure tree generation

Each module is exposed as a subcommand within this unified CLI.

Subcommands:
  ast                   Parse and visualise AST nodes
  metadata              Extract structured metadata from source files
  class                 Extract class definitions
  function              Extract function-level metadata
  main                  Detect `main()` functions
  body                  Extract all function bodies (excluding main)
  call-graph            Construct a function call graph
  inline-comment        Extract inline comments from code
  project-info          Retrieve README, license and GitHub info
  build                 Parse build files (CMakeLists.txt, Makefile)
  dependencies          Analyse include dependencies
  structure-tree        Generate directory structure tree
  test                  Detect test files and frameworks
  software-type         Classify repo as app, lib, etc.
  doxygen               Parse Doxygen XML documentation

Usage:
    python -m inspect4cpp.cli.cli <subcommand> [OPTIONS]

Version:
    Displayed using the -v or --version flag
"""

import click

# Optional versioning support
try:
    import pkg_resources

    __version__ = pkg_resources.get_distribution("inspect4cpp").version
except Exception:
    __version__ = "0.1.0"

# Import all CLI entry points
from inspect4cpp.cli.ast_parser_cli import cli as ast_parser_cli
from inspect4cpp.cli.metadata_extractor_cli import cli as metadata_extractor_cli
from inspect4cpp.cli.class_extractor_cli import cli as class_extractor_cli
from inspect4cpp.cli.function_extractor_cli import cli as function_extractor_cli
from inspect4cpp.cli.main_detector_cli import cli as main_detector_cli
from inspect4cpp.cli.body_detector_cli import cli as body_detector_cli
from inspect4cpp.cli.call_graph_extractor_cli import cli as call_graph_extractor_cli
from inspect4cpp.cli.inline_comment_extractor_cli import (
    cli as inline_comment_extractor_cli,
)
from inspect4cpp.cli.project_info_extractor_cli import cli as project_info_extractor_cli
from inspect4cpp.cli.build_parser_cli import cli as build_parser_cli
from inspect4cpp.cli.dependencies_extractor_cli import cli as dependencies_extractor_cli
from inspect4cpp.cli.structure_tree_cli import cli as structure_tree_cli
from inspect4cpp.cli.test_detector_cli import cli as test_detector_cli
from inspect4cpp.cli.software_type_detector_cli import cli as software_type_detector_cli
from inspect4cpp.cli.doxygen_parser_cli import cli as doxygen_parser_cli


@click.group(
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=True,
)
@click.version_option(
    __version__, "-v", "--version", message="%(prog)s version %(version)s"
)
@click.pass_context
def cli(ctx):
    """
    Top-level CLI for inspect4cpp.

    Run `inspect4cpp <subcommand> --help` to see options for each module.
    """
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())
        ctx.exit()


# Register subcommands in the same order as in the Streamlit UI
cli.add_command(ast_parser_cli, name="ast")
cli.add_command(metadata_extractor_cli, name="metadata")
cli.add_command(class_extractor_cli, name="class")
cli.add_command(function_extractor_cli, name="function")
cli.add_command(main_detector_cli, name="main")
cli.add_command(body_detector_cli, name="body")
cli.add_command(call_graph_extractor_cli, name="call-graph")
cli.add_command(inline_comment_extractor_cli, name="inline-comment")
cli.add_command(project_info_extractor_cli, name="project-info")
cli.add_command(build_parser_cli, name="build")
cli.add_command(dependencies_extractor_cli, name="dependencies")
cli.add_command(structure_tree_cli, name="structure-tree")
cli.add_command(test_detector_cli, name="test")
cli.add_command(software_type_detector_cli, name="software-type")
cli.add_command(doxygen_parser_cli, name="doxygen")


if __name__ == "__main__":
    cli()
