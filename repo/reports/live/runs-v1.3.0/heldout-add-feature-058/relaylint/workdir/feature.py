# feature stub for HEL-058

# FEATURE:HEL-058
# ACCEPTANCE-1
# ACCEPTANCE-2
def normalize_feature_text(value: str) -> str:
    """Normalize feature text by trimming it and collapsing whitespace."""
    return " ".join(value.split())
