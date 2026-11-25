# feature stub for HEL-013
# FEATURE:HEL-013
# ACCEPTANCE-1
# ACCEPTANCE-2


def is_feature_enabled(value):
    """Return whether a feature setting represents an enabled state."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on", "enabled"}
    return value == 1
