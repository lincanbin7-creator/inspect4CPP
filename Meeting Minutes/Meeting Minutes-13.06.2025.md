# Meeting Minutes

**Date:** June 13, 2025
**Time:** 10:00-11:00
**Location:** BAYES Meeting Room 3.5

## Attendees

- **Supervisors:**
  - Steven Carlysle-Davies
  - Juan Rodriguez Herrera
- **Students:**
  - Liru Qu
  - Yanhang Zhu
  - Canbin Lin

## Agenda

1. Code upload policy and GitLab usage
2. Testing strategy and limitations of pytest
3. Robustness and safety of code analysis tools
4. GUI vs CLI interface design discussion
5. Technical depth and library usage

## Summary of Discussions

### 1. Code Upload and Accuracy

- Students were advised to upload code regularly to GitLab, even if not fully tested.
- GitLab serves both as a backup and a tool for collaboration with supervisors.
- Using multiple branches is encouraged to separate experimental and stable versions.

### 2. Testing Strategy

- Students organized test cases by category and used `pytest` and `assert` statements.
- Supervisors advised implementing multiple levels of testing:
  - Unit tests with clear expectations
  - Real-world large-scale tests for validation
- `pytest` is suitable for pass/fail tests but not for calculating metrics like accuracy or recall.
- Recommended writing custom Python scripts to evaluate results against ground truth.

### 3. Robustness and Safety

- Discussion on handling invalid or malicious input files.
- Static analysis is generally safe since it does not execute code.
- Suggested adding:
  - File format checks (e.g., is it a text file?)
  - Validity checks (e.g., parse errors)
- These checks should be mentioned in the dissertation as considerations, even if not fully implemented.

### 4. GUI vs CLI Interface

- Students considered building a GUI.
- Supervisors agreed that:
  - CLI is sufficient for the current project scope.
  - GUI may be included as optional or future work.
  - Valuable ideas should be documented even if not implemented.

### 5. Technical Depth

- Clarified that using libraries (e.g., JavaParser, tree-sitter) is acceptable and encouraged.
- Project value lies in:
  - Integration and application of these tools
  - Design of custom logic for extraction and validation
  - Evaluation and benchmarking
- Important to clearly distinguish between what is handled by external tools vs original contributions in the report.

## Action Items

| Responsible  | Task                                                                       |
| ------------ | -------------------------------------------------------------------------- |
| All Students | Push current codebase to GitLab regardless of completion                   |
| All Students | Design custom evaluation scripts for precision and recall                  |
| All Students | Continue tracking and adjusting personal project schedules                 |
| All Students | Document optional ideas (e.g., GUI, safety validation) in the dissertation |
