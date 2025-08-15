# Meeting Minutes

**Date:** August 13, 2025

**Time:** 11:30–12:00

**Location:** Microsoft Teams (online)

## Attendees

* **Supervisor:** Juan Rodriguez Herrera
* **Student:** Canbin Lin

## Agenda

1. Supervisor's high‑level feedback on dissertation draft
2. Post‑meeting revisions made by the student
3. Installation issues (Click version; libclang/LLVM on Cirrus & laptop)
4. Next steps for docs, repo hygiene, and dissertation

## Summary of Discussions

### 1) Dissertation Feedback (high‑level)

* Supervisor provided overall comments; detailed line notes were shared separately.
* Themes: clarity/flow, avoid ambiguous or absolute wording, tighten claims, and ensure section alignment.

### 2) Revisions Completed After the Meeting

* Softer wording: "are often" → "may be" where appropriate (avoid absolutes).
* Expanded context on repo size/language complexity with a clearer C++ discussion.
* Added citations for **Click** and **Streamlit** in the interface sentence.
* Refined sentence on multi‑language tools to emphasise depth of repository characterisation.
* Removed redundant mentions of JSON/HTML.
* Added an intro paragraph to **Static Code Analysis Methods**.
* Enlarged three figures (architecture + Streamlit UI); updated AST pipeline diagram (input shape → parallelogram).
* Revised **Main Detector** description (removed leading `int`, tightened phrasing).
* Added **Appendix A** (CLI options) and **Appendix B** (repo list); inserted in‑text references.
* Removed potentially ambiguous concluding sentence in performance section.
* Usability section: added task format and participant count.
* Unit testing: specified number of test cases.
* Integration testing: listed seven workflows and tabulated them.
* Clarified enhancements: explicit Doxygen‑XML module + Web UI utility.

### 3) Installation Issues Reported by Supervisor

* **Click version pin**: `click==8.2.1` not available on PyPI; installation failed when resolving dependencies.
* **libclang/LLVM**: `libclang` not found (pkg‑config could not locate `clang.pc`); error suggests installing LLVM or setting `LIBCLANG_PATH`; same on Cirrus.
* Risk: reviewers may face identical issues; instructions must work on Cirrus.

### 4) Resolution / Follow‑up

* Student confirmed these issues were **resolved after the meeting** (updated pins/instructions, environment setup).
* To ensure reproducibility: document supported Click version (e.g., 8.1.x), `libclang` discovery, `LIBCLANG_PATH`, and `PKG_CONFIG_PATH` examples; test fresh installs on Cirrus.

## Action Items

| Responsible     | Task                                                                                                                                                                                |
| --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Canbin Lin      | Update **pyproject.toml** to a PyPI‑available Click version; re‑lock dependencies.                                                                                                  |
| Canbin Lin      | Write **install.md**: OS‑specific steps for LLVM/libclang; examples of `LIBCLANG_PATH` and `PKG_CONFIG_PATH`; how to verify with `llvm-config --version` / `pkg-config --list-all`. |
| Canbin Lin      | Add startup checks/logging: print detected libclang path and guidance if missing.                                                                                                   |
| Canbin Lin      | Test clean install on **Cirrus** (fresh venv); capture elapsed install/config times; confirm CLI/Web UI run.                                                                        |
| Canbin Lin      | Reflect fixes in **README** and **usage.md**; link troubleshooting section.                                                                                                         |
| Juan R. Herrera | Re‑test installation following updated docs; send any further comments on the dissertation.                                                                                         |
