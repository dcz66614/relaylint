# feature stub for HEL-053

# FEATURE:HEL-053
# ACCEPTANCE-1
# ACCEPTANCE-2
def feature_enabled(value: object) -> bool:
    """Return whether a feature flag value is enabled.

    Boolean values are used directly; strings are interpreted case-insensitively
    so common configuration values such as ``"true"`` and ``"on"`` work.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return False
