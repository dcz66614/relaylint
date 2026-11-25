"""Shared delivery-tree exclusion rules (FIX-R2).

Single source of truth for the exclusion lists used by both
tools/generate_manifest.py and tools/build_delivery.py. Previously the two
tools each defined their own copies of these constants (same values, but
duplicated); final review R2 noted the FIX-R1 claim of a "shared exclusion
table" was really only a shared convention. Import from here instead.
"""
from __future__ import annotations

# Directory names excluded anywhere in the tree.
# FIX-R17: ".pytest_cache" joins the list — the R15/R16 builds swept
# pytest's cache directory into the package twice (it is regenerable
# test-runner state, like __pycache__); excluding it here fixes the
# leak at the shared source of truth instead of relying on a manual
# pre-build cleanup.
EXCLUDE_DIRS = frozenset({"__pycache__", ".git", ".pytest_cache"})
# Path prefixes (relative to the package root) excluded from the delivery.
EXCLUDE_PREFIXES = ("repo/build/", "repo/demo-output/")
# File-name suffixes excluded from the delivery.
EXCLUDE_SUFFIXES = (".pyc", ".DS_Store")


def is_excluded(rel: str, parts, exclude_exact=frozenset()) -> bool:
    """True if a file at package-relative path `rel` (with path `parts`)
    must not ship in the delivery tree."""
    if rel in exclude_exact:
        return True
    if any(part in EXCLUDE_DIRS for part in parts):
        return True
    if any(rel.startswith(p) for p in EXCLUDE_PREFIXES):
        return True
    if any(rel.endswith(s) for s in EXCLUDE_SUFFIXES):
        return True
    return False
