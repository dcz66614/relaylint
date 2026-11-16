"""Feature flag helpers for the pilot application."""

from __future__ import annotations

import os


_TRUE_VALUES = frozenset({"1", "true", "yes", "on", "enabled"})
_FALSE_VALUES = frozenset({"0", "false", "no", "off", "disabled"})


def is_feature_enabled(name: str, *, default: bool = False) -> bool:
    """Return whether a feature is enabled by its ``FEATURE_<NAME>`` env var.

    Values are matched case-insensitively after trimming whitespace. If the
    variable is unset or empty, ``default`` is returned. Unrecognized values
    also use ``default`` so a typo cannot silently enable a feature.
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("feature name must be a non-empty string")
    key = "FEATURE_" + "_".join(name.strip().upper().replace("-", "_").split())
    value = os.environ.get(key, "").strip().lower()
    if value in _TRUE_VALUES:
        return True
    if value in _FALSE_VALUES:
        return False
    return bool(default)
