# FEATURE:HEL-013
# ACCEPTANCE-1
# ACCEPTANCE-2


def feature_enabled(config, name):
    """Return whether *name* is enabled in a feature configuration mapping."""
    if not hasattr(config, "get"):
        raise TypeError("config must provide a get method")
    return bool(config.get(name, False))
