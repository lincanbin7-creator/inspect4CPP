"""
test_detector.py
=================================================

This module analyzes a C/C++ project directory to identify test-related source files
and infer which unit testing frameworks they use (e.g., GoogleTest, Catch2, Boost.Test, etc.).

Detection Heuristics
--------------------
The scanner uses a combination of techniques:
1. **Path and filename keywords**: e.g., files/folders containing "test", "spec", "qa", etc.
2. **Regex-based signature detection**:
   - `#include` directives unique to each framework
   - Macros and test case declarations (e.g., `TEST`, `BOOST_AUTO_TEST_CASE`)
3. **Custom test signal patterns**:
   - Use of `main()`, `assert()`, or hardcoded markers like "PASS", "FAIL", etc.

Performance
-----------
- File scanning is parallelized using a thread pool (`ThreadPoolExecutor`)
- Scans only file headers (up to `max_bytes`) for efficiency

Extension
---------
- Custom frameworks can be added via `extra_framework_defs`
- Additional file/path heuristics via `extra_keywords`

Example Usage
-------------
>>> from test_detector import detect_tests_in_project
>>> result = detect_tests_in_project("my_project")
>>> print(result["framework"])        # e.g., "GoogleTest"
>>> print(result["test_files"])       # list of detected test file paths
>>> print(result["framework_summary"]) # {'GoogleTest': 3, 'Custom': 1}

Return Format
-------------
{
    "test_files": [ "path/to/test.cpp", ... ],
    "framework": "GoogleTest",  # Most frequent framework (may be None)
    "detected_macros": [ "\\bTEST\\s*\\(", ... ],
    "files_detail": [
        {
            "path": "test/foo_test.cpp",
            "frameworks": ["GoogleTest"],
            "macros": [...],
            "includes": [...],
            "custom_signs": [...],
            "confidence": 0.85
        },
        ...
    ],
    "framework_summary": {
        "GoogleTest": 3,
        "Custom": 1,
        ...
    }
}
"""

from __future__ import annotations

import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Pattern, Tuple

try:
    from inspect4cpp.utils.file_utils import collect_all_files
except Exception:  # pragma: no cover
    collect_all_files = None  # type: ignore


# ------------ Configuration ------------

SOURCE_SUFFIXES = (".c", ".cc", ".cpp", ".cxx", ".h", ".hpp")

DEFAULT_TEST_NAME_KEYWORDS: Tuple[str, ...] = (
    "test",
    "tests",
    "testcase",
    "testcases",
    "spec",
    "specs",
    "unittest",
    "it",
    "integration",
    "functional",
    "e2e",
    "qa",
)

RAW_FRAMEWORK_DEFS: Dict[str, Dict[str, List[str]]] = {
    "Catch2": {
        "include": [r'#include\s*["<]catch2?/catch\.hpp[">]'],
        "macro": [r"\bTEST_CASE\s*\(", r"\bSCENARIO\s*\("],
    },
    "GoogleTest": {
        "include": [r'#include\s*["<]gtest/gtest\.h[">]'],
        "macro": [
            r"\bTEST\s*\(",
            r"\bTEST_F\s*\(",
            r"\bTEST_P\s*\(",
            r"\bTYPED_TEST\s*\(",
        ],
    },
    "Boost.Test": {
        "include": [r'#include\s*["<]boost/test/unit_test\.hpp[">]'],
        "macro": [r"\bBOOST_(AUTO|FIXTURE|DATA)_TEST_CASE\b"],
    },
    "doctest": {
        "include": [r'#include\s*["<]doctest\.h[">]'],
        "macro": [r"\bTEST_CASE\s*\(", r"\bSUBCASE\s*\("],
    },
    "QtTest": {
        "include": [r"#include\s*<QtTest/.*>"],
        "macro": [r"\bQTEST_(APPLESS|MAIN)\b", r"\bQVERIFY\b", r"\bQCOMPARE\b"],
    },
    "CppUTest": {
        "include": [r'#include\s*["<]CppUTest/TestHarness\.h[">]'],
        "macro": [r"\bTEST_GROUP\s*\(", r"\bTEST\s*\("],
    },
    "Criterion": {
        "include": [r'#include\s*["<]criterion/criterion\.h[">]'],
        "macro": [r"\bTest\s*\("],
    },
    "Unity": {
        "include": [r'#include\s*["<]unity\.h[">]'],
        "macro": [r"\bTEST_ASSERT_\w+\s*\("],
    },
}

# Individual custom signals
MAIN_SIGN = r"\bmain\s*\("
CUSTOM_TEST_SIGNS = [
    MAIN_SIGN,
    r"\bassert\s*\(",
    r"#include\s*<cassert>",
    r'"PASS"',
    r'"FAIL"',
    r"\btests?_failed\b",
]


@dataclass
class DetectedTestFile:
    path: str
    frameworks: List[str] = field(default_factory=list)
    macros: List[str] = field(default_factory=list)
    includes: List[str] = field(default_factory=list)
    custom_signs: List[str] = field(default_factory=list)
    confidence: float = 0.0

    def merge(self, other: "DetectedTestFile") -> None:
        self.frameworks = sorted(set(self.frameworks + other.frameworks))
        self.macros = sorted(set(self.macros + other.macros))
        self.includes = sorted(set(self.includes + other.includes))
        self.custom_signs = sorted(set(self.custom_signs + other.custom_signs))
        self.confidence = max(self.confidence, other.confidence)


def _compile_framework_defs(
    raw_defs: Dict[str, Dict[str, List[str]]],
) -> Dict[str, Dict[str, List[Pattern[str]]]]:
    return {
        fw: {
            "include": [re.compile(p, re.IGNORECASE) for p in defs.get("include", [])],
            "macro": [re.compile(p, re.IGNORECASE) for p in defs.get("macro", [])],
        }
        for fw, defs in raw_defs.items()
    }


def _compile_patterns(patterns: Iterable[str]) -> List[Pattern[str]]:
    return [re.compile(p, re.IGNORECASE) for p in patterns]


COMPILED_FRAMEWORK_DEFS = _compile_framework_defs(RAW_FRAMEWORK_DEFS)
COMPILED_CUSTOM_SIGNS = _compile_patterns(CUSTOM_TEST_SIGNS)


def _path_looks_like_test(path: Path, keywords: Tuple[str, ...]) -> bool:
    """Return True if any keyword appears in any path segment (except drive) or file stem."""
    parts_lower = [seg.lower() for seg in path.parts]
    if any(any(k in seg for k in keywords) for seg in parts_lower[:-1]):
        return True
    if any(k in path.stem.lower() for k in keywords):
        return True
    return False


def _iter_all_files(root: Path) -> Iterable[Path]:
    """Yield all files under root. Prefer collect_all_files if available."""
    if collect_all_files is not None:
        try:
            for f in collect_all_files(str(root)):
                yield Path(f)
            return
        except Exception:
            pass
    for r, _, files in os.walk(root):
        for fn in files:
            yield Path(r) / fn


def _read_head(path: Path, size: int) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            return f.read(size)
    except Exception:
        return ""


def _scan_file(
    path: Path,
    root: Path,
    compiled_defs: Dict[str, Dict[str, List[Pattern[str]]]],
    compiled_custom: List[Pattern[str]],
    keywords: Tuple[str, ...],
    max_bytes: int,
    relpath_cache: Dict[Path, str],
) -> Optional[DetectedTestFile]:
    """Scan a single file and return a DetectedTestFile if it looks like a test."""
    if path.suffix.lower() not in SOURCE_SUFFIXES:
        return None

    path_hint = _path_looks_like_test(path, keywords)
    content = _read_head(path, max_bytes)
    if not content:
        return None

    rel = relpath_cache.setdefault(path, os.path.relpath(path, root))

    detected = DetectedTestFile(path=rel)

    # Framework detection
    for fw, pats in compiled_defs.items():
        include_hits = [p.pattern for p in pats["include"] if p.search(content)]
        macro_hits = [p.pattern for p in pats["macro"] if p.search(content)]
        if include_hits or macro_hits:
            detected.frameworks.append(fw)
            detected.includes.extend(include_hits)
            detected.macros.extend(macro_hits)

    # Custom-test signals, only if no framework found
    if not detected.frameworks:
        custom_hits = [p.pattern for p in compiled_custom if p.search(content)]
        # Require more than just a lone main()
        if custom_hits:
            if set(custom_hits) - {MAIN_SIGN}:  # has something besides main
                detected.frameworks.append("Custom")
                detected.custom_signs.extend(custom_hits)
            else:
                custom_hits = []  # ignore lone main

    # If still empty and path didn't look like a test, ignore
    if not detected.frameworks:
        if not path_hint:
            return None
        # Path suggests test but no macros/signals found: choose to ignore to reduce false positives
        return None

    # Confidence scoring (simple but quantity-aware)
    score = 0.0
    if path_hint:
        score += 0.30
    if detected.includes:
        score += min(0.30, 0.10 * len(detected.includes))
    if detected.macros:
        score += min(0.30, 0.10 * len(detected.macros))
    if detected.custom_signs:
        score += min(0.20, 0.05 * len(detected.custom_signs))
    detected.confidence = min(score, 1.0)

    return detected


def detect_tests_in_project(
    project_path: str,
    max_bytes: int = 65_536,
    workers: Optional[int] = None,
    extra_framework_defs: Optional[Dict[str, Dict[str, List[str]]]] = None,
    extra_keywords: Optional[Iterable[str]] = None,
    scan_headers: bool = True,
    scan_even_if_no_path_hint: bool = False,
) -> Dict:
    """
    Scan a project directory and detect C/C++ test files and their frameworks.

    Parameters
    ----------
    project_path:
        Root directory of the project.
    max_bytes:
        Max bytes to read from each file head when scanning.
    workers:
        Number of threads for scanning. ``None`` lets ThreadPoolExecutor choose.
    extra_framework_defs:
        Additional framework regex definitions to merge. Same structure as
        RAW_FRAMEWORK_DEFS.
    extra_keywords:
        Additional keywords for path/filename heuristics.
    scan_headers:
        If False, header files (.h/.hpp) are ignored.
    scan_even_if_no_path_hint:
        If True, scan all source files, ignoring path heuristics (slower, but safer).

    Returns
    -------
    dict
        See module docstring “Return Structure”.
    """
    root = Path(project_path).resolve()

    # suffix filter
    suffixes = SOURCE_SUFFIXES if scan_headers else (".c", ".cc", ".cpp", ".cxx")

    def suffix_ok(p: Path) -> bool:
        return p.suffix.lower() in suffixes

    # merge frameworks
    compiled_defs = COMPILED_FRAMEWORK_DEFS
    if extra_framework_defs:
        merged = {**RAW_FRAMEWORK_DEFS, **extra_framework_defs}
        compiled_defs = _compile_framework_defs(merged)

    # merge keywords
    keywords = tuple({*DEFAULT_TEST_NAME_KEYWORDS, *(extra_keywords or [])})

    files = [p for p in _iter_all_files(root) if suffix_ok(p)]

    rel_cache: Dict[Path, str] = {}
    detected: List[DetectedTestFile] = []

    def submit(executor, p: Path):
        if not scan_even_if_no_path_hint and not _path_looks_like_test(p, keywords):
            return None
        return executor.submit(
            _scan_file,
            p,
            root,
            compiled_defs,
            COMPILED_CUSTOM_SIGNS,
            keywords,
            max_bytes,
            rel_cache,
        )

    futures = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for p in files:
            fut = submit(ex, p)
            if fut is not None:
                futures.append(fut)
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                detected.append(res)

    # merge duplicates (unlikely but safe)
    uniq: Dict[str, DetectedTestFile] = {}
    for item in detected:
        if item.path in uniq:
            uniq[item.path].merge(item)
        else:
            uniq[item.path] = item

    files_final = list(uniq.values())

    framework_summary: Dict[str, int] = {}
    for f in files_final:
        for fw in f.frameworks:
            framework_summary[fw] = framework_summary.get(fw, 0) + 1

    dominant_framework = (
        max(framework_summary, key=framework_summary.get) if framework_summary else None
    )

    return {
        "test_files": sorted(f.path for f in files_final),
        "framework": dominant_framework,
        "detected_macros": sorted({m for f in files_final for m in f.macros}),
        "files_detail": [asdict(f) for f in files_final],
        "framework_summary": framework_summary,
    }
