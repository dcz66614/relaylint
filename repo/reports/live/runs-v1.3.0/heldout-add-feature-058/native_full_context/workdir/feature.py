# FEATURE:HEL-058
# ACCEPTANCE-1
# ACCEPTANCE-2


def add_feature(features, feature):
    """Return a copy of *features* with *feature* present exactly once.

    The input may be any iterable of feature values. Returning a new list
    leaves the caller's collection unchanged.
    """
    result = list(features)
    if feature not in result:
        result.append(feature)
    return result
