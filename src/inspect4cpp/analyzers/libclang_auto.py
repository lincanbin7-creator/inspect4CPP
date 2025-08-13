"""
libclang_auto.py
===============================================================================
Robust, cross-platform libclang auto-discovery and initialisation.

Purpose
-------
Many users (especially on HPC clusters without root privileges) install the
PyPI wheels for either `libclang` or `clang` (which ship the shared library),
whilst others rely on system/conda/LLVM packages. This module locates the
libclang shared library across those environments and initialises
`clang.cindex` without requiring users to set environment variables manually.

How to use
----------
Place this file in your package (e.g., `inspect4cpp/analyzers/libclang_auto.py`)
and import it *before* importing anything that touches `clang.cindex`:

    # In ast_parser.py (top of file)
    from . import libclang_auto  # side-effect: initialises libclang

    import clang.cindex
    # ...

Discovery order
---------------
1) ENV: `LIBCLANG_PATH`
   - Accepts either a *file* path to libclang (e.g. /path/libclang.so)
     or a *directory* containing libclang.*.
2) PyPI wheels:
   - `libclang` wheel:  site-packages/libclang/lib/libclang.*
   - `clang`   wheel:  site-packages/clang/native/libclang.*  (or /lib/)
3) `pkg-config --libs clang`
   - Parse `-L` directories and search for libclang.* in them.
4) `ctypes.util.find_library("clang")` combined with common library dirs
5) OS-specific fallbacks
   - Linux:   several common distro/LLVM locations
   - macOS:   Homebrew/MacPorts-style locations
   - Windows: Common LLVM install locations

Behaviour
---------
- Sets `LIBCLANG_PATH` (directory) if not already set.
- On POSIX, prepends the chosen directory to `LD_LIBRARY_PATH` to help the
  dynamic loader resolve dependencies.
- Prefers `clang.cindex.Config.set_library_file(<absolute file>)` for robustness.
- Eagerly loads the library via `ctypes.CDLL` to fail fast with a helpful error.
- If `clang.cindex` is already configured (e.g., by the caller), we leave it.

Notes
-----
- This module performs initialisation on import by default. If you prefer
  manual control, comment out the auto-run block at the bottom and call
  `initialize_libclang()` yourself at programme start-up.
- Logging is controlled by the `LIBCLANG_VERBOSE` environment variable:
  set to "1" to enable, anything else to keep quiet.
- The code avoids logging configuration; messages (when enabled) go to stderr.

Licence
-------
MIT-style; adapt as needed in your project.
"""

from __future__ import annotations

import ctypes
import glob
import os
import platform
import subprocess
from pathlib import Path
from typing import List, Optional


# ------------------------------- Utilities ------------------------------------


def _is_shared_object(p: Path) -> bool:
    """Return True if `p` looks like a libclang shared library for this platform."""
    sysname = platform.system()
    name = p.name
    lower = name.lower()
    if sysname == "Windows":
        # e.g. libclang.dll
        return lower.startswith("libclang") and lower.endswith(".dll")
    elif sysname == "Darwin":
        # e.g. libclang.dylib
        return name.startswith("libclang") and p.suffix == ".dylib"
    else:
        # Linux/Unix: libclang.so or versioned (libclang.so.18 / libclang-18.so.1)
        return name.startswith("libclang") and (name.endswith(".so") or ".so." in name)


def _pick_best(candidates: List[Path]) -> Optional[Path]:
    """
    Choose the most suitable candidate:
    - Prefer a bare name (libclang.so / .dylib / .dll)
    - Otherwise pick the longest filename (typically the most versioned one)
    """
    cands = [
        p
        for p in candidates
        if p and p.exists() and p.is_file() and _is_shared_object(p)
    ]
    if not cands:
        return None
    bare_names = {"libclang.so", "libclang.dylib", "libclang.dll"}
    for p in cands:
        if p.name in bare_names:
            return p
    # Fall back to “most specific” version (longest file name)
    return sorted(cands, key=lambda p: len(p.name))[-1]


def _stderr(msg: str) -> None:
    try:
        import sys

        sys.stderr.write(msg)
    except Exception:
        pass


# --------------------------- Candidate collectors -----------------------------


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


def _candidates_from_pip() -> List[Path]:
    """
    Discover libclang from PyPI wheels:

    - PyPI 'libclang' layout:
        site-packages/libclang/lib/libclang.*
    - PyPI 'clang' layout (ships clang.cindex and native libs):
        site-packages/clang/native/libclang.*
        site-packages/clang/lib/libclang.*  (seen on some builds)

    Return concrete file candidates.
    """
    cands: List[Path] = []

    # 1) 'libclang' wheel
    try:
        import libclang  # type: ignore

        lib_dir = Path(libclang.__file__).parent / "lib"
        if lib_dir.is_dir():
            cands += [Path(x) for x in glob.glob(str(lib_dir / "libclang.*"))]
    except Exception:
        pass

    # 2) 'clang' wheel (clang.cindex bindings)
    try:
        import clang  # type: ignore

        base = Path(clang.__file__).parent
        for sub in ("native", "lib", ""):
            d = base / sub if sub else base
            if d.is_dir():
                cands += [Path(x) for x in glob.glob(str(d / "libclang.*"))]
    except Exception:
        pass

    return cands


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
        Path("/usr/lib64"),  # RHEL/CentOS style
        Path("/lib64"),  # RHEL/CentOS style
        Path("/usr/lib/x86_64-linux-gnu"),
        Path("/lib/x86_64-linux-gnu"),
        Path("/usr/lib/llvm-18/lib"),
        Path("/usr/lib/llvm-17/lib"),
        Path("/usr/lib/llvm-16/lib"),
        Path("/opt/llvm/lib"),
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
            Path("/usr/lib/llvm-20/lib/libclang.so"),
            Path("/usr/lib/llvm-19/lib/libclang.so"),
            Path("/usr/lib/llvm-18/lib/libclang.so"),
            Path("/usr/lib/llvm-17/lib/libclang.so"),
            Path("/usr/lib/llvm-16/lib/libclang.so"),
            Path("/usr/lib/x86_64-linux-gnu/libclang.so"),
            Path("/usr/local/lib/libclang.so"),
            Path("/usr/lib64/libclang.so"),
            Path("/lib64/libclang.so"),
        ]
    elif sysname == "Darwin":
        return [
            Path("/opt/homebrew/opt/llvm/lib/libclang.dylib"),  # Apple Silicon Homebrew
            Path("/usr/local/opt/llvm/lib/libclang.dylib"),  # Intel Homebrew
            Path("/opt/local/lib/libclang.dylib"),  # MacPorts (less common)
        ]
    elif sysname == "Windows":
        return [
            Path("C:/Program Files/LLVM/bin/libclang.dll"),
            Path("C:/LLVM/bin/libclang.dll"),
        ]
    return []


# ---------------------------- Core resolution ---------------------------------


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

    # 2) PyPI wheels (both 'libclang' and 'clang' layouts)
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
        "libclang not found. Install the pip wheel `libclang` or `clang`, or LLVM on "
        f"your system, or set LIBCLANG_PATH to either the libclang file or its containing "
        f"directory. System: {platform.system()}, Arch: {platform.machine()}"
    )


def _prepend_env(var: str, value: str) -> None:
    """Prepend `value` to PATH-like env var `var`, avoiding duplicates."""
    cur = os.environ.get(var, "")
    parts = [value] + ([p for p in cur.split(os.pathsep) if p] if cur else [])
    seen = set()
    dedup: List[str] = []
    for p in parts:
        if p not in seen:
            seen.add(p)
            dedup.append(p)
    os.environ[var] = os.pathsep.join(dedup)


def _already_configured_filename() -> Optional[str]:
    """
    Return the filename currently configured in clang.cindex.Config (if any),
    otherwise None. Some versions raise when not configured; we handle that.
    """
    try:
        from clang.cindex import Config

        try:
            return Config().get_filename()  # may raise if unset
        except Exception:
            return None
    except Exception:
        return None


def initialize_libclang(verbose: bool | None = None) -> Path:
    """
    Resolve and initialise clang.cindex with the chosen libclang.
    Returns the absolute file path to the loaded shared library.

    If `verbose` is None, it is controlled by the environment variable
    LIBCLANG_VERBOSE == "1".
    """
    if verbose is None:
        verbose = os.getenv("LIBCLANG_VERBOSE", "0") == "1"

    # Respect pre-configuration: if someone has already set Config.set_library_file()
    # (or otherwise made it resolvable), do nothing.
    pre = _already_configured_filename()
    if pre and Path(pre).exists():
        if verbose:
            _stderr(f"[libclang] already configured: {pre}\n")
        # Best effort: export directory for downstream tools
        os.environ.setdefault("LIBCLANG_PATH", str(Path(pre).parent))
        if platform.system() != "Windows":
            _prepend_env("LD_LIBRARY_PATH", str(Path(pre).parent))
        # Eagerly load for early failure if broken
        try:
            ctypes.CDLL(pre)
        except OSError as e:
            raise RuntimeError(
                "Configured libclang failed to load.\n"
                f"  Configured: {pre}\n"
                f"  LIBCLANG_PATH={os.environ.get('LIBCLANG_PATH')}\n"
                f"  LD_LIBRARY_PATH={os.environ.get('LD_LIBRARY_PATH')}\n"
                f"  Error: {e}"
            ) from e
        return Path(pre)

    # Otherwise, locate a suitable library
    lib_path = locate_libclang()
    lib_dir = str(lib_path.parent)

    # Export LIBCLANG_PATH as a directory to help downstream probes (dir or file both work).
    os.environ.setdefault("LIBCLANG_PATH", lib_dir)

    # On POSIX, help the dynamic linker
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
        _stderr(f"[libclang] using: {lib_path}\n")

    return lib_path


# ----------------------------- Auto-run on import -----------------------------

_LOADED = False
if not _LOADED:
    # Default to quiet unless LIBCLANG_VERBOSE=1
    initialize_libclang(verbose=None)
    _LOADED = True
