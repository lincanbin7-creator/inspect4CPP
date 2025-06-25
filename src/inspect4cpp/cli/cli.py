"""
cli.py

inspect4cpp: Unified CLI for C/C++ static analysis.

Aggregates subcommands for comprehensive static analysis and
metadata extraction on C/C++ codebases.

Subcommands:
  ast-parser               AST parsing and printing
  metadata-extractor       Structured metadata extraction
  function-extractor       Function-level analysis
  class-extractor          Class definitions extraction
  dependencies-extractor   Dependency analysis
  build-parser             Build metadata extraction (CMake/Makefile)
  doxygen-parser           Doxygen XML documentation parsing
  call-graph-extractor     Function call graph extraction
  main-detector            Main function detection
  body-detector            Body feature extraction (excluding main)
  project-info-extractor   README, license, stars extraction
  software-type-detector   Repository software type classification
  test-detector            Test files detection

Usage:
    python -m inspect4cpp.cli.cli <subcommand> [OPTIONS]

Version:
    Displayed with `-v` or `--version` flag.
"""
import click
import pkg_resources

# Attempt to retrieve package version; fallback to default
try:
    __version__ = pkg_resources.get_distribution("inspect4cpp").version
except pkg_resources.DistributionNotFound:
    __version__ = "0.1.0"

# Import each subcommand entry point
from inspect4cpp.cli.ast_parser_cli import cli as ast_parser_cli
from inspect4cpp.cli.metadata_extractor_cli import cli as metadata_extractor_cli
from inspect4cpp.cli.function_extractor_cli import cli as function_extractor_cli
from inspect4cpp.cli.class_extractor_cli import cli as class_extractor_cli
from inspect4cpp.cli.dependencies_extractor_cli import cli as dependencies_extractor_cli
from inspect4cpp.cli.build_parser_cli import cli as build_parser_cli
from inspect4cpp.cli.doxygen_parser_cli import cli as doxygen_parser_cli
from inspect4cpp.cli.call_graph_extractor_cli import cli as call_graph_extractor_cli
from inspect4cpp.cli.main_detector_cli import cli as main_detector_cli
from inspect4cpp.cli.body_detector_cli import cli as body_detector_cli
from inspect4cpp.cli.project_info_extractor_cli import cli as project_info_extractor_cli
from inspect4cpp.cli.software_type_detector_cli import cli as software_type_detector_cli
from inspect4cpp.cli.test_detector_cli import cli as test_detector_cli

@cliclick.group(
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=True
)
@click.version_option(__version__, "-v", "--version", message="%(prog)s version %(version)s")
@click.pass_context
def cli(ctx):
    """
    Top-level CLI group for inspect4cpp.

    Run `inspect4cpp <subcommand> --help` for details on a specific command.
    """
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())
        ctx.exit()

# Register subcommands
cli.add_command(ast_parser_cli,              name="ast-parser")
cli.add_command(metadata_extractor_cli,      name="metadata-extractor")
cli.add_command(function_extractor_cli,      name="function-extractor")
cli.add_command(class_extractor_cli,         name="class-extractor")
cli.add_command(dependencies_extractor_cli,  name="dependencies-extractor")
cli.add_command(build_parser_cli,            name="build-parser")
cli.add_command(doxygen_parser_cli,          name="doxygen-parser")
cli.add_command(call_graph_extractor_cli,    name="call-graph-extractor")
cli.add_command(main_detector_cli,           name="main-detector")
cli.add_command(body_detector_cli,           name="body-detector")
cli.add_command(project_info_extractor_cli,  name="project-info-extractor")
cli.add_command(software_type_detector_cli,  name="software-type-detector")
cli.add_command(test_detector_cli,           name="test-detector")

if __name__ == "__main__":
    cli()