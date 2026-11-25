# feature stub for HEL-053

# FEATURE:HEL-053
# ACCEPTANCE-1
# ACCEPTANCE-2
def add_feature(items, feature):
    """Return a copy of *items* with *feature* appended."""
    result = list(items)
    result.append(feature)
    return result
