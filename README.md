# inspect4C++

[![Project Status: Active – The project is in active development](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

<img src="docs/images/inspect4cpp_icon.png" alt="inspect4C++ logo" width="200"/>

**inspect4C++** is a modular static analysis toolkit for C++ codebases.
It extracts structural and semantic insights from source code — including functions, classes, documentation, dependencies, and project structure — without requiring compilation.

> Inspired by [inspect4py](https://github.com/SoftwareUnderstanding/inspect4py), reimagined to address the complexity of modern C++ projects.

`inspect4C++` provides both a **command-line interface** and a **web-based UI** for running its analysis modules.

---

## Features

* Modules based on both AST and non-AST analysis
* Dual interface: CLI and Streamlit-based web app
* Outputs in structured JSON and human-readable HTML

See the [Full Feature Overview](docs/index.md) for details.

---

## Quick Start

### Installation

> **Requirement:** Python >= 3.10 (due to usage of PEP 604 `str | None` syntax, not supported in Python < 3.10)

```bash
git clone <repository-url>
cd <repository-directory>
python3.10 -m venv venv
source venv/bin/activate
pip install .        # For CLI only
pip install .'[web]' # For CLI + web interface
```

**Windows (PowerShell)**:

```powershell
git clone <repository-url>
cd <repository-directory>
py -3.10 -m venv venv
venv\Scripts\Activate.ps1
pip install .        # For CLI only
pip install .'[web]' # For CLI + web interface
```

See the [Installation Guide](docs/install.md) for detailed system requirements, including libclang setup.

---

## Usage

inspect4C++ can be used via the command line or through a web browser.

### Command-Line Usage

Basic syntax:

```bash
inspect4cpp <subcommand> [options]
```

Examples:

```bash
inspect4cpp function test/ --output-json --output-html
inspect4cpp class src/ --output-json --out-dir results/
```

Common output flags:

* `--output-json` – generate machine-readable output
* `--output-html` – generate human-readable HTML (requires `--output-json`)
* `--pretty` – print formatted JSON to console
* `--out-dir PATH` – specify output directory (default: `outputs/`)

See the [Usage Guide](docs/usage.md) for all subcommands and advanced options.

### Web Interface Usage

Launch the web-based interface:

```bash
streamlit run src/inspect4cpp/web/home.py
```

Then open your browser at [http://localhost:8501](http://localhost:8501) to browse available modules, visualise results, and interactively analyse your project.

---

## Documentation

You can build and preview documentation locally using MkDocs:

```bash
pip install mkdocs mkdocs-material
mkdocs serve
```

View it in your browser at: [http://localhost:8000](http://localhost:8000)

To generate a static HTML site:

```bash
mkdocs build
```

Outputs will be written to the `site/` directory.

---

## Output Formats

Most modules generate results in both machine- and human-readable formats:

* `.json`: structured data for automation
* `.html`: browsable reports

Schemas and examples are available in the [Output Documentation](docs/output.md).

---

## Repository

Source code available at:

[https://git.ecdf.ed.ac.uk/msc-24-25/s2666548](https://git.ecdf.ed.ac.uk/msc-24-25/s2666548)

---

## Licence

inspect4C++ is released under an open-source licence. Please refer to the `LICENSE` file in the repository for full details.
