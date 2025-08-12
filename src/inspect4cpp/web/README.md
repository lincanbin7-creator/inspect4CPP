# Web Module

The **web** module provides a browser-based user interface for running *inspect4C++* analysis modules.
It is implemented using [Streamlit](https://streamlit.io/) and mirrors the functionality of the CLI in an interactive format.

## Structure

* **`home.py`**
  The main entry point for the web UI. It renders the landing page and navigation to all available modules.
* **`modules/`**
  Contains individual Streamlit pages, each corresponding to a specific analyser in `inspect4cpp/analyzers`.
  Examples:

  * `ast_parser_module.py` – AST visualisation page
  * `call_graph_extractor_module.py` – Call graph generation page
  * `project_info_extractor_module.py` – Project-level metadata page
* **`assets/`**
  Contains static resources for the web UI, such as:

  * `inspect4cpp_icon.png` – The project logo displayed in the UI

## Running the Web UI

From the project root:

```bash
streamlit run src/inspect4cpp/web/home.py
```

By default, Streamlit will open the UI in your default browser at:

```
http://localhost:8501
```