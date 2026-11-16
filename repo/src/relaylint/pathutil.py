"""Pure path-parsing contract helpers (R1-07).

These functions are OS-INDEPENDENT string contracts: they prove what
RelayLint's evidence-path rules accept or reject, on any machine. They do
NOT prove Windows or macOS filesystem behaviour -- that needs a real run
on the platform (see repo/reports/platforms/). A contract pass on Linux
never upgrades a Windows/macOS status past ``unverified``.

Rules (mirroring core._path, the runtime authority):
* evidence paths are canonical relative POSIX-style paths;
* absolute paths, backslashes, drive letters (``C:``), empty parts, ``.``
  and ``..`` are all rejected;
* spaces and non-ASCII names are allowed as ordinary characters;
* RelayLint compares evidence paths as exact strings. Windows filesystems
  may fold case, so a case-only rename is a DIFFERENT evidence path here
  until a real Windows run says otherwise.
"""
from __future__ import annotations

from pathlib import PurePosixPath

FORBIDDEN_REASONS = {
    "absolute": "absolute paths are not allowed",
    "backslash": "backslash separators are not allowed",
    "drive": "drive-letter paths (C:) are not allowed",
    "empty_part": "empty path component (// or trailing /) is not allowed",
    "dot_part": "'.' components are not allowed",
    "dotdot_part": "'..' components are not allowed",
    "nul": "NUL bytes are not allowed",
    "empty": "empty path is not allowed",
}


def classify_evidence_path(path: str) -> dict:
    """Classify one evidence path string under the contract rules."""
    if not isinstance(path, str) or not path:
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["empty"]}
    if "\x00" in path:
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["nul"]}
    if "\\" in path:
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["backslash"]}
    if ":" in path:
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["drive"]}
    posix = PurePosixPath(path)
    if posix.is_absolute():
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["absolute"]}
    parts = path.split("/")
    if any(part == "" for part in parts):
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["empty_part"]}
    if any(part == "." for part in parts):
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["dot_part"]}
    if any(part == ".." for part in parts):
        return {"path": path, "allowed": False, "reason": FORBIDDEN_REASONS["dotdot_part"]}
    return {"path": path, "allowed": True, "reason": "canonical relative path"}


def has_windows_drive(path: str) -> bool:
    """True when the string starts with a Windows drive prefix (``C:``)."""
    return len(path) >= 2 and path[1] == ":" and path[0].isalpha()


def casefold_equal(a: str, b: str) -> bool:
    """Case-insensitive name comparison (a Windows-filesystem property).

    RelayLint itself compares evidence paths exactly; this helper only
    documents that the underlying filesystem may fold case.
    """
    return a.casefold() == b.casefold()
