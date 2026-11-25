"""Small feature implementation for HEL-018."""

# FEATURE:HEL-018
# ACCEPTANCE-1
# ACCEPTANCE-2
def feature_hel018(value):
    """Return a normalized, non-empty feature value as text.

    Empty or whitespace-only inputs produce an empty string. Other values are
    converted to text and stripped of surrounding whitespace.
    """
    if value is None:
        return ""
    return str(value).strip()
