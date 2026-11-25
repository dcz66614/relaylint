# feature stub for HEL-023

# FEATURE:HEL-023
# ACCEPTANCE-1
# ACCEPTANCE-2
def normalize_feature_text(value):
    """Return text with surrounding whitespace removed and internal spacing collapsed."""
    return " ".join(str(value).split())
