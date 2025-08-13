# Integration Testing

This document describes the approach, scope, and procedures for integration testing within the *inspect4C++* project.

Integration testing verifies that individual modules and components work together as expected.
For *inspect4C++*, this involves ensuring that the CLI, web UI, and analysis modules interact correctly and produce consistent results.

---

## Objectives

* Validate the end-to-end flow from input (source files or projects) to final output.
* Ensure the CLI and web UI return consistent results for the same analysis.
* Detect issues that occur only when modules are combined.
* Verify that shared utilities behave correctly when called by multiple components.

---

## Scope

Integration tests in *inspect4C++* cover:

1. **CLI and Analyser Modules**

   * Running CLI subcommands with various input types.
   * Confirming output structure and content.

2. **Web UI Modules**

   * Loading Streamlit module pages and running analyses.
   * Comparing displayed results with CLI output.

3. **Cross-Module Interactions**

   * Verifying that utilities in `utils/` work seamlessly across CLI and web modules.
   * Ensuring data is passed correctly between modules.

---

## Test Environment

* **Python**: 3.10+
* **Libraries**: All dependencies in `requirements.txt`
* **Additional tools**:

  * [pytest](https://docs.pytest.org/) for test execution

---

## Test Data

Integration tests use:

* **Sample open-source C++ projects**

---

## Reporting

* Test results are printed to the console.
* Failures should be reviewed to determine whether they are caused by:

  * Module-level bugs
  * Interface/interaction issues
  * Test data changes