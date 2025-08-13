# inspect4C++

[![Project Status: Active – The project is in active development](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

<img src="images/inspect4cpp_icon.png" alt="inspect4C++ logo" width="200"/>

**inspect4C++** is a modular static analysis toolkit for C++ codebases.
It extracts structural and semantic insights from source code — including functions, classes, documentation, dependencies, and project structure — without requiring compilation.

> Inspired by [inspect4py](https://github.com/SoftwareUnderstanding/inspect4py), reimagined to address the complexity of modern C++ projects.

`inspect4C++` provides both a **command-line interface** and a **web-based UI** for running its analysis modules.

## Installation Guide

### System Requirements

* **Python >= 3.10 (required)**
  This project uses Python 3.10's [PEP 604](https://peps.python.org/pep-0604/) union type syntax (e.g. `str | None`),
  which is **not supported** in Python 3.9 or lower.
  If you are on Python < 3.10, please upgrade before installing.

  <details>
  <summary>Quick example: create a Python 3.10 virtual environment</summary>

  **Linux / macOS:**

  ```bash
  python3.10 -m venv venv
  source venv/bin/activate
  ```

  **Windows (PowerShell):**

  ```powershell
  py -3.10 -m venv venv
  venv\Scripts\Activate.ps1
  ```

  </details>

* libclang (version 16.0 or higher recommended) – used for C++ AST analysis

* It is recommended to use a virtual environment for dependency isolation

### Clone the Repository

You may clone the repository using either of the following methods:

* HTTPS:

  ```bash
  git clone https://git.ecdf.ed.ac.uk/msc-24-25/s2666548.git
  ```

* SSH:

  ```bash
  git clone git@git.ecdf.ed.ac.uk:msc-24-25/s2666548.git
  ```

Navigate into the project directory:

```bash
cd s2666548
```

## Install Dependencies

### Dependency Summary

#### Core dependencies (for CLI functionality):

* click==8.2.1 – Command-line parsing
* libclang>=16.0 – C++ AST analysis (Clang-based)
* json2html==1.3.0 – Render JSON data as HTML
* markdown==3.8.2 – Markdown rendering
* pillow==11.3.0 – Image processing
* requests==2.32.4 – HTTP requests

#### Optional dependencies (for Web interface):

* streamlit==1.47.0 – Interactive web interface
* streamlit-lottie==0.0.5 – Support for Lottie animations

### Installation Commands

#### Linux / macOS:

```bash
python3.10 -m venv venv
source venv/bin/activate

pip install .
```

#### Windows (PowerShell):

```powershell
py -3.10 -m venv venv
venv\Scripts\Activate.ps1

pip install .
```

#### To install CLI + Web interface:

```bash
pip install .'[web]'
```
