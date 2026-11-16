# feature stub for PIL-003

# FEATURE:PIL-003
# ACCEPTANCE-1
# ACCEPTANCE-2
def is_feature_enabled(feature_flags, feature_name):
    """Return whether a named feature is enabled in a mapping or collection."""
    if hasattr(feature_flags, "get"):
        return bool(feature_flags.get(feature_name, False))
    return feature_name in feature_flags
