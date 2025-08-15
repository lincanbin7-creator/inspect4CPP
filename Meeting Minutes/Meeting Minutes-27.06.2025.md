# Meeting Minutes

**Date:** June 27, 2025
**Time:** 10:00-11:00
**Location:** BAYES Meeting Room 3.5

## Attendees

* **Supervisors:**

  * Steven
  * Juan
* **Students:**

  * Liru Qu
  * Yanhang Zhu
  * Canbin Lin

## Agenda

1. Representing relationships between C/C++ header (`.h`) and source (`.c/.cpp`) files
2. Directory-info scope (sections to prioritise) and JSON–HTML output parity
3. Testing strategy (unit vs. large-repo tests) and regression testing with fixed commits
4. Limits of static analysis and documenting assumptions
5. Next-week plans and meeting scheduling

## Summary of Discussions

### 1) Header–Source Relationships

* Treat a header and its paired source file as two parts of the **same component**; header–source links are expected and less informative than **relationships across different files/modules** (e.g., `products.c` ↔ `stock.c`). Focus visualisation/analysis on cross-file relationships rather than reiterating trivial header–source links.

### 2) Directory Info & Output Parity

* Earlier mismatches came from comparing **single-file JSON** vs **whole-repo HTML**; when scopes match, JSON ↔ HTML are consistent—so it’s valid to **render HTML directly from JSON**.
* Directory-info has many sections; for this project, prioritise **calls/dependencies and repository-level structure** over generic items like README/licence, which add less novelty here.

### 3) Testing & Regression

* Use many **small, focused unit tests** for specific language features; add at least one **automated whole-repo test**, but keep evaluation/verification manual for the paper.
* **Regression testing:** re-run full unit & integration suites after major changes; compare outputs; pin real repositories to **specific commits** to avoid moving targets.

### 4) Static Analysis Limits & Assumptions

* It’s acceptable to **document limitations** (e.g., code may parse but not compile; tool does not execute or enforce access rules); detect clearly invalid inputs and fail gracefully.

### 5) Planning & Scheduling

* Next-week availability noted (one supervisor away; the other available in Edinburgh/online); students to message if a meeting is needed **before Friday**.

## Action Items

| Responsible          | Task                                                                                                 |
| -------------------- | ---------------------------------------------------------------------------------------------------- |
| All Students         | Emphasise **cross-file** relationships in visuals; avoid duplicating trivial header–source links.    |
| All Students         | Ensure JSON–HTML **parity** by comparing like-for-like scopes; render HTML from JSON where possible. |
| All Students         | Expand **unit tests** (small, feature-specific); add one pinned-commit **whole-repo** test.          |
| All Students         | Set up **regression tests** (rerun suites after major changes; compare outputs).                     |
| All Students         | Document **limitations** and input-validation behaviour in the dissertation.                         |
| Students/Supervisors | Coordinate next meeting with Juan **before Friday** if needed.                                       |
