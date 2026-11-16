"""Small helpers for adding features to a collection."""


# FEATURE:PIL-003
# ACCEPTANCE-1
# ACCEPTANCE-2
def add_feature(features, feature):
    """Return a copy of *features* with *feature* appended.

    The input collection is left unchanged.
    """
    result = list(features)
    result.append(feature)
    return result
