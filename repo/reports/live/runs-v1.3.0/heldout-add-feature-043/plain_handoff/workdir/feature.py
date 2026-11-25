# FEATURE:HEL-043
# ACCEPTANCE-1
# ACCEPTANCE-2
def feature_enabled(value):
    """Return whether a feature value is enabled."""
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return bool(value)
