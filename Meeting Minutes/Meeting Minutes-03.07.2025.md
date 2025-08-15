# Meeting Minutes

**Date:** July 3, 2025

**Time:** 10:00-11:00

**Location:** Microsoft Teams (online)

## Attendees

* **Supervisor:**

  * Juan Rodriguez Herrera
* **Student:**

  * Canbin Lin

## Agenda

1. Status update on unit tests for all core modules (AST-based & Non-AST)
2. Dissertation progress (Background & Related Work done) and plan for Methodology
3. Plan for Web Interface of *inspect4C++*
4. Next-week tasks and scheduling

## Summary of Discussions

### 1) Unit Tests — Core Modules Completed

**AST-based Analysis**

* AST Parser — parse full AST with optional node-kind/depth filters
* Metadata Extractor — functions, structs, classes, enums, constants
* Class Extractor — names, inheritance, methods, members
* Function Extractor — name, return type, parameters, location (non-`main`)
* Main Detector — locate `main()` entry points
* Body Detector — user-defined function bodies/signatures (excluding `main`)
* Call Graph Extractor — cross-file caller–callee relations (incl. nested)
* Inline Comment Extractor — inline/Doxygen-style comment association

**Non-AST Metadata Analysis**

* Project Info Extractor — README, licence, repo-level information
* Build Parser — CMake/Makefile targets, flags, structure
* Dependencies Extractor — `#include` mapping across files
* Structure Tree Generator — hierarchical folders/file types
* Test Detector — test files & frameworks (e.g., GoogleTest, Catch2, Boost.Test)
* Software Type Detector — application/library/package/script
* Doxygen Parser — parse Doxygen-generated XML for classes/functions

### 2) Dissertation Progress

* **Completed:** Background and Related Work sections.
* **Next:** draft/complete Methodology chapter aligned with implemented modules.

### 3) Web Interface Plan

* Implement Streamlit-based Web UI that reuses the shared analysis pipeline; expose upload/config panels and JSON/HTML outputs.

### 4) Scheduling

* Next check-in to review Methodology draft and initial Web UI.

## Action Items

| Responsible       | Task                                                         |
| ----------------- | ------------------------------------------------------------ |
| Canbin Lin        | Complete **Methodology** chapter draft                       |
| Canbin Lin        | Implement **Web Interface** (Streamlit) for *inspect4C++*    |
| Canbin Lin        | Run end-to-end tests on several repos; push results and code |
| Juan R. Herrera   | Review Methodology outline and provide feedback              |
| Canbin Lin & Juan | Schedule next meeting after Methodology draft is shared      |
