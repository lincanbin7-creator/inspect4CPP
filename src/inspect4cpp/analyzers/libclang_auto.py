"""
libclang_auto.py
====================================================================
Robust, cross-platform libclang auto-discovery and initialization.

Purpose
-------
Many users (especially on HPC clusters without root privileges) install the
`libclang` Python wheel, while others rely on system/conda/LLVM packages.
This module locates the libclang shared library in a variety of environments
and initializes `clang.cindex` without requiring users to set environment
variables manually.

How to use
----------
Place this file in your package (e.g., `inspect4cpp/analyzers/libclang_auto.py`)
and import it *before* importing anything that touches `clang.cindex`:

    # In ast_parser.py (top of file)
    from . import libclang_auto  # side-effect: initializes libclang

    import clang.cindex
    # ...

Discovery order
---------------
1) ENV: `LIBCLANG_PATH`
   - Accepts either a *file* path to libclang (e.g. /path/libclang.so)
     or a *directory* containing libclang.*.
2) pip wheel: `site-packages/libclang/lib/libclang.*`
3) `pkg-config --libs clang`
   - Parse `-L` directories and search for libclang.* in them.
4) `ctypes.util.find_library("clang")` combined with common library dirs
5) OS-specific fallbacks
   - Linux:   /usr/lib/llvm-XX/lib/libclang.so, /usr/lib/x86_64-linux-gnu/libclang.so
   - macOS:   /opt/homebrew/opt/llvm/lib/libclang.dylib, /usr/local/opt/llvm/lib/libclang.dylib
   - Windows: C:/Program Files/LLVM/bin/libclang.dll, C:/LLVM/bin/libclang.dll

Behavior
--------
- Sets `LIBCLANG_PATH` (directory) if not already set.
- On POSIX, prepends the chosen directory to `LD_LIBRARY_PATH` to help the
  dynamic loader resolve dependencies.
- Prefers `clang.cindex.Config.set_library_file(<absolute file>)` for robustness.
- Eagerly loads the library via `ctypes.CDLL` to fail fast with a helpful error.

Notes
-----
- This module performs initialization on import by default. If you prefer
  manual control, comment out the auto-run block at the bottom and call
  `initialize_libclang()` yourself at program startup.
- The code avoids logging configuration; printouts go to stderr when `verbose=True`.

License
-------
MIT-style; adapt as needed in your project.
"""

from __future__ import annotations

import glob
import os
import platform
import subprocess
from pathlib import Path
from typing import List, Optional


def _is_shared_object(p: Path) -> bool:
    """Return True if `p` looks like a libclang shared library for this platform."""
    sysname = platform.system()
    name = p.name.lower()
    if sysname == "Windows":
        return name.startswith("libclang") and name.endswith(".dll")
    elif sysname == "Darwin":
        # e.g., libclang.dylib
        return p.name.startswith("libclang") and p.suffix == ".dylib"
    else:
        # Linux/Unix: libclang.so or versioned (libclang.so.18)
        return p.name.startswith("libclang") and (p.suffix == ".so" or ".so." in p.name)


def _pick_best(candidates: List[Path]) -> Optional[Path]:
    """
    Choose the most suitable candidate:
    - Prefer a bare name (libclang.so / .dylib / .dll)
    - Otherwise pick the longest filename (typically the most versioned one)
    """
    cands = [
        p for p in candidates if p.exists() and p.is_file() and _is_shared_object(p)
    ]
    if not cands:
        return None
    # Prefer the bare file names
    bare_names = {"libclang.so", "libclang.dylib", "libclang.dll"}
    for p in cands:
        if p.name in bare_names:
            return p
    # Else pick the one with the longest filename (often highest version suffix)
    return sorted(cands, key=lambda p: len(p.name))[-1]


def _candidates_from_env() -> List[Path]:
    """
    If LIBCLANG_PATH is set, accept both a file path and a directory path.
    """
    env = os.getenv("LIBCLANG_PATH")
    if not env:
        return []
    p = Path(env)
    if p.is_file():
        return [p]
    if p.is_dir():
        return [Path(x) for x in glob.glob(str(p / "libclang.*"))]
    return []


def _pip_libclang_dir() -> Optional[Path]:
    """
    Return the `site-packages/libclang/lib` directory if the pip wheel is installed.
    """
    try:
        import libclang  # type: ignore
    except Exception:
        return None
    libdir = Path(libclang.__file__).parent / "lib"
    return libdir if libdir.is_dir() else None


def _candidates_from_pip() -> List[Path]:
    """
    Return candidate files from the pip-provided libclang package.
    """
    libdir = _pip_libclang_dir()
    if not libdir:
        return []
    return [Path(x) for x in glob.glob(str(libdir / "libclang.*"))]


def _candidates_from_pkg_config() -> List[Path]:
    """
    Use `pkg-config --libs clang` to discover -L directories and search in them.
    """
    try:
        out = subprocess.check_output(
            ["pkg-config", "--libs", "clang"], stderr=subprocess.DEVNULL
        ).decode()
    except Exception:
        return []
    libdirs: List[Path] = []
    for tok in out.split():
        if tok.startswith("-L"):
            libdirs.append(Path(tok[2:]))
    cands: List[Path] = []
    for d in libdirs:
        cands.extend(Path(x) for x in glob.glob(str(d / "libclang.*")))
    return cands


def _candidates_from_find_library() -> List[Path]:
    """
    Resolve ctypes.util.find_library('clang') into concrete paths by searching
    common library directories if the result is not an absolute path.
    """
    import ctypes.util

    name = ctypes.util.find_library("clang")
    if not name:
        return []
    p = Path(name)
    if p.is_absolute():
        return [p] if p.exists() else []
    # Search typical locations with the returned soname/basename
    search_dirs = [
        Path("/usr/lib"),
        Path("/usr/local/lib"),
        Path("/lib"),
        Path("/usr/lib/x86_64-linux-gnu"),
        Path("/usr/lib/llvm-18/lib"),
        Path("/usr/lib/llvm-17/lib"),
        Path("/usr/lib/llvm-16/lib"),
    ]
    cands: List[Path] = []
    for d in search_dirs:
        cands.extend(Path(x) for x in glob.glob(str(d / name)))
    return cands


def _fallback_candidates() -> List[Path]:
    """
    OS-specific fallback absolute paths to try as a last resort.
    """
    sysname = platform.system()
    if sysname == "Linux":
        return [
            Path("/usr/lib/llvm-18/lib/libclang.so"),
            Path("/usr/lib/llvm-17/lib/libclang.so"),
            Path("/usr/lib/llvm-16/lib/libclang.so"),
            Path("/usr/lib/x86_64-linux-gnu/libclang.so"),
            Path("/usr/local/lib/libclang.so"),
        ]
    elif sysname == "Darwin":
        return [
            Path("/opt/homebrew/opt/llvm/lib/libclang.dylib"),
            Path("/usr/local/opt/llvm/lib/libclang.dylib"),
        ]
    elif sysname == "Windows":
        return [
            Path("C:/Program Files/LLVM/bin/libclang.dll"),
            Path("C:/LLVM/bin/libclang.dll"),
        ]
    return []


def locate_libclang() -> Path:
    """
    Locate the libclang shared library file according to the discovery order.
    Returns the absolute path to the chosen library file.
    Raises RuntimeError if nothing suitable is found.
    """
    # 1) ENV
    best = _pick_best(_candidates_from_env())
    if best:
        return best.resolve()

    # 2) pip libclang
    best = _pick_best(_candidates_from_pip())
    if best:
        return best.resolve()

    # 3) pkg-config
    best = _pick_best(_candidates_from_pkg_config())
    if best:
        return best.resolve()

    # 4) find_library + common dirs
    best = _pick_best(_candidates_from_find_library())
    if best:
        return best.resolve()

    # 5) fallbacks
    best = _pick_best(_fallback_candidates())
    if best:
        return best.resolve()

    raise RuntimeError(
        f"libclang not found. Install the pip wheel `libclang`, or LLVM on your system, "
        f"or set LIBCLANG_PATH to either the libclang file or its containing directory. "
        f"System: {platform.system()}, Arch: {platform.machine()}"
    )


def _prepend_env(var: str, value: str) -> None:
    """Prepend `value` to PATH-like env var `var`, avoiding duplicates."""
    cur = os.environ.get(var, "")
    parts = [value] + ([p for p in cur.split(os.pathsep) if p] if cur else [])
    seen = set()
    dedup = []
    for p in parts:
        if p not in seen:
            seen.add(p)
            dedup.append(p)
    os.environ[var] = os.pathsep.join(dedup)


def initialize_libclang(verbose: bool = True) -> Path:
    """
    Resolve and initialize clang.cindex with the chosen libclang.
    Returns the absolute file path to the loaded shared library.
    """
    lib_path = locate_libclang()
    lib_dir = str(lib_path.parent)

    # Export LIBCLANG_PATH as a directory to help any downstream probes.
    os.environ.setdefault("LIBCLANG_PATH", lib_dir)

    # On POSIX, make sure the dynamic linker can see the directory.
    if platform.system() != "Windows":
        _prepend_env("LD_LIBRARY_PATH", lib_dir)

    # Configure clang.cindex with an explicit file (most reliable)
    from clang.cindex import Config

    try:
        Config.set_library_file(str(lib_path))
    except Exception:
        # Fall back to setting the directory if direct file fails
        Config.set_library_path(lib_dir)

    # Eagerly load to surface issues early with a clear message
    import ctypes

    try:
        ctypes.CDLL(str(lib_path))
    except OSError as e:
        raise RuntimeError(
            "Failed to load libclang.\n"
            f"  Attempted: {lib_path}\n"
            f"  LIBCLANG_PATH={os.environ.get('LIBCLANG_PATH')}\n"
            f"  LD_LIBRARY_PATH={os.environ.get('LD_LIBRARY_PATH')}\n"
            f"  Error: {e}"
        ) from e

    if verbose:
        import sys

        sys.stderr.write(f"[libclang] using: {lib_path}\n")

    return lib_path


# --- Auto-run on import (comment out if you prefer manual control) -----------------
_LOADED = False
if not _LOADED:
    initialize_libclang(verbose=True)
    _LOADED = True
# -----------------------------------------------------------------------------------
