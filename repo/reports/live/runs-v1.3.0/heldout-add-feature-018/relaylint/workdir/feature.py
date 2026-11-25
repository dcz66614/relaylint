# feature stub for HEL-018
# FEATURE:HEL-018
# ACCEPTANCE-1
# ACCEPTANCE-2


def unique_items(items):
    """Return the items in their original order, omitting duplicates."""
    result = []
    seen = set()
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result
