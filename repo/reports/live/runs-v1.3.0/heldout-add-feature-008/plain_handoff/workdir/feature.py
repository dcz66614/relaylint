# feature stub for HEL-008
# FEATURE:HEL-008
# ACCEPTANCE-1
# ACCEPTANCE-2


def feature_enabled(value: object) -> bool:
    """Return whether a feature flag value is enabled.

    Booleans are handled directly; strings accept common affirmative values.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on", "enabled"}
    return False
