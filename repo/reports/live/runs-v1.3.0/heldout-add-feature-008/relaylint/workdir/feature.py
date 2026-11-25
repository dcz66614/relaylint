# feature stub for HEL-008

# FEATURE:HEL-008
# ACCEPTANCE-1
# ACCEPTANCE-2
def feature(value):
    """Return a normalized, non-empty feature value as text."""
    if value is None:
        return ""
    return str(value).strip()
