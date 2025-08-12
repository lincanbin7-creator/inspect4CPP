# CLI Module

The command-line interface (CLI) is one of the two primary ways to run *inspect4C++* analysis modules, the other being the Streamlit-based web UI.
It is implemented with [Click](https://click.palletsprojects.com/) and provides a consistent set of sub-commands that map directly to the analysers in `inspect4cpp/analyzers`.

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

List available sub-commands:

```bash
python -m inspect4cpp.cli --help
```

Run a specific analyser:

```bash
python -m inspect4cpp.cli <subcommand> [options]
```

## Common Sub-Commands

AST-based analysis:

* `ast` – Parse C++ files and output an abstract syntax tree.
* `metadata` – Extract global functions, structs, classes, enums, and constants.
* `class` – Extract class names, inheritance, methods, and member variables.
* `function` – Extract non-main function metadata.
* `main` – Detect `main()` or equivalent entry points.
* `body` – Extract function bodies and signatures.
* `call-graph` – Generate a cross-file call graph.
* `inline-comment` – Extract inline documentation comments.

Non-AST metadata analysis:

* `project-info` – Retrieve high-level project information.
* `build` – Parse CMake/Makefiles for build metadata.
* `dependencies` – Extract and map file-level dependencies.
* `structure-tree` – Generate a directory structure tree.
* `test` – Detect and classify test-related files.
* `software-type` – Classify a project (library, application, etc.).
* `doxygen` – Parse Doxygen-generated XML documentation.

## Examples

```bash
# Run call graph analysis on a project
python -m inspect4cpp.cli call-graph ./project

# Extract class metadata for a directory
python -m inspect4cpp.cli class src/

# Detect test files in a repository
python -m inspect4cpp.cli test .
```

## Full Usage

For detailed, module-by-module CLI instructions (including all options and examples), see the [Usage Guide](../../../docs/usage.md).
