"""Feature implementation for PIL-008."""

# FEATURE:PIL-008
# ACCEPTANCE-1
# ACCEPTANCE-2
def feature_status(enabled: bool) -> str:
    """Return a readable status for whether the feature is enabled."""
    return "enabled" if enabled else "disabled"
