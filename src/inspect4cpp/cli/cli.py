"""
cli.py

Top-level command-line interface for inspect4cpp.

This CLI groups together subcommands for inspecting and analyzing C++ code using libclang.

Currently supported commands:
- ast-parser : Parse C++ files or directories and inspect their AST structure.

Usage examples:

  # Show help for all available commands
  python -m inspect4cpp.cli.cli --help

  # Run the AST parser on a file
  python -m inspect4cpp.cli.cli ast-parser tests/test_files/example_1.cpp -o result.json
"""

import click
from inspect4cpp.cli.ast_parser_cli import ast_cli

@click.group()
def cli():
    """inspect4cpp: A modular C++ code inspection toolkit."""
    pass

# Register subcommands
cli.add_command(ast_cli, name="ast-parser")

if __name__ == "__main__":
    cli()