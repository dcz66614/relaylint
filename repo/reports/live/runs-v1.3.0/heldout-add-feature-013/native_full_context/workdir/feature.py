# feature stub for HEL-013
# FEATURE:HEL-013
# ACCEPTANCE-1
# ACCEPTANCE-2


def word_count(text: str) -> int:
    """Return the number of whitespace-separated words in *text*."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return len(text.split())
