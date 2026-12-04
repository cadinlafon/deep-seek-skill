"""Shared helpers for Deep Seek audit scripts.

Standard library only. Python 3.8+.
Nothing in this module writes to the filesystem or the network.
"""

from __future__ import annotations

import math
import os
import re
import subprocess
from typing import Dict, Iterator, List, Optional, Set

VERSION = "1.0.0"

# Directories that are almost never first-party source code.
DEFAULT_EXCLUDED_DIRS: Set[str] = {
    ".git", ".hg", ".svn", "node_modules", "bower_components", "vendor",
    ".venv", "venv", "env", "__pycache__", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".tox", ".nox", "dist", "build", "out", ".next", ".nuxt",
    ".svelte-kit", ".output", ".vercel", ".netlify", ".turbo", ".parcel-cache",
    ".cache", "coverage", ".nyc_output", "target", ".gradle", ".idea",
    ".vscode", ".terraform", ".serverless", ".wrangler", ".firebase",
    "Pods", "DerivedData", ".dart_tool", ".expo",
}

BINARY_EXTENSIONS: Set[str] = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".tiff", ".svgz",
    ".pdf", ".zip", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".jar", ".war",
    ".class", ".so", ".dylib", ".dll", ".exe", ".bin", ".o", ".a", ".wasm",
    ".mp3", ".mp4", ".m4a", ".wav", ".mov", ".avi", ".webm", ".ogg", ".flac",
    ".woff", ".woff2", ".ttf", ".otf", ".eot", ".psd", ".sketch", ".fig",
    ".sqlite", ".db", ".pyc", ".pyo", ".apk", ".ipa", ".dmg", ".iso",
}


def walk_files(root: str, excluded_dirs: Optional[Set[str]] = None,
               max_depth: Optional[int] = None) -> Iterator[str]:
    """Yield file paths under root, skipping excluded directories and symlinks."""
    excluded = DEFAULT_EXCLUDED_DIRS if excluded_dirs is None else excluded_dirs
    root = os.path.abspath(root)
    base_depth = root.rstrip(os.sep).count(os.sep)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        depth = dirpath.rstrip(os.sep).count(os.sep) - base_depth
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in excluded and not os.path.islink(os.path.join(dirpath, d))
        )
        if max_depth is not None and depth >= max_depth:
            dirnames[:] = []
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                continue
            yield path


def is_probably_binary(path: str, sniff_bytes: int = 4096) -> bool:
    ext = os.path.splitext(path)[1].lower()
    if ext in BINARY_EXTENSIONS:
        return True
    try:
        with open(path, "rb") as fh:
            chunk = fh.read(sniff_bytes)
    except OSError:
        return True
    return b"\x00" in chunk


def read_text(path: str, max_bytes: int) -> Optional[str]:
    """Read a text file, returning None if too large, binary, or unreadable."""
    try:
        if os.path.getsize(path) > max_bytes:
            return None
    except OSError:
        return None
    if is_probably_binary(path):
        return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def rel(path: str, root: str) -> str:
    return os.path.relpath(path, root).replace(os.sep, "/")


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts: Dict[str, int] = {}
    for ch in value:
        counts[ch] = counts.get(ch, 0) + 1
    length = len(value)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def redact(value: str, keep: int = 4) -> str:
    """Return a safe preview of a secret: a short prefix, then the length.

    Never returns more than `keep` characters of the original value, and never
    more than a quarter of it for short values.
    """
    value = value.strip()
    if not value:
        return "<empty>"
    shown = min(keep, max(0, len(value) // 4))
    return f"{value[:shown]}…[redacted, {len(value)} chars]"


PLACEHOLDER_PATTERNS = [
    re.compile(p, re.IGNORECASE) for p in [
        r"^x{3,}$", r"^\*{3,}$", r"^\.{3,}$", r"^-+$", r"^0+$", r"^1234",
        r"your[_\-\s]?(api[_\-\s]?)?(key|secret|token|password)",
        r"^<[^>]+>$", r"^\$\{[^}]+\}$", r"^\{\{[^}]+\}\}$", r"^%\([^)]+\)s$",
        r"^\{[^}]+\}$", r"^\$\{", r"^\{[A-Za-z_][\w\[\]'\".]*\}",
        r"^\$[A-Z_][A-Z0-9_]*$", r"^process\.env", r"^os\.environ", r"^env\(",
        r"changeme", r"change[_\-]?me", r"placeholder", r"example", r"dummy",
        r"sample", r"^test$", r"^testing$", r"^secret$", r"^password$",
        r"^passw0rd$", r"^redacted", r"^none$", r"^null$", r"^undefined$",
        r"^todo", r"^fixme", r"replace[_\-]?me", r"^insert", r"^fake",
        r"^mock", r"^demo", r"not[_\-]?a[_\-]?real", r"^xxx", r"^abc123",
        r"^s3cr3t$", r"^my[_\-]?secret", r"^super[_\-]?secret",
    ]
]


def looks_like_placeholder(value: str) -> bool:
    v = value.strip().strip("'\"`")
    if not v:
        return True
    if any(p.search(v) for p in PLACEHOLDER_PATTERNS):
        return True
    # Very low character diversity: "aaaaaaaa", "abababab".
    if len(set(v)) <= 3 and len(v) >= 6:
        return True
    return False


def git_tracked_files(root: str) -> Optional[Set[str]]:
    """Return the set of git-tracked paths relative to root, or None if not a repo.

    Read-only: runs `git ls-files`.
    """
    try:
        proc = subprocess.run(
            ["git", "-C", root, "ls-files", "-z", "--full-name"],
            capture_output=True, timeout=30, check=False,
        )
        top = subprocess.run(
            ["git", "-C", root, "rev-parse", "--show-toplevel"],
            capture_output=True, timeout=30, check=False, text=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0 or top.returncode != 0:
        return None
    toplevel = os.path.realpath(top.stdout.strip())
    root_real = os.path.realpath(root)
    result: Set[str] = set()
    for entry in proc.stdout.decode("utf-8", "replace").split("\0"):
        if not entry:
            continue
        abs_path = os.path.join(toplevel, entry)
        try:
            relpath = os.path.relpath(abs_path, root_real)
        except ValueError:
            continue
        if relpath.startswith(".."):
            continue
        result.add(relpath.replace(os.sep, "/"))
    return result


def which(cmd: str) -> Optional[str]:
    from shutil import which as _which
    return _which(cmd)


def add_common_exclude_arg(parser) -> None:
    parser.add_argument(
        "--exclude", action="append", default=[], metavar="DIR",
        help="Additional directory name to skip (repeatable).",
    )


def excluded_dirs_from_args(extra: List[str]) -> Set[str]:
    return set(DEFAULT_EXCLUDED_DIRS) | {e.strip("/") for e in extra if e}
