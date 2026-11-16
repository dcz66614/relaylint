# feature stub for PIL-008

# FEATURE:PIL-008
# ACCEPTANCE-1
# ACCEPTANCE-2
def add_feature(features, feature):
    """Return a new list containing ``feature`` if it is not already present.

    The input collection is left unchanged, so callers can safely reuse it.
    """
    result = list(features)
    if feature not in result:
        result.append(feature)
    return result
