"""Small helper for adding a feature to a collection of feature names."""


# FEATURE:HEL-008
# ACCEPTANCE-1
# ACCEPTANCE-2
def add_feature(features, feature):
    """Return a new list containing ``feature`` if it is not already present.

    The input collection is left unchanged, and existing order is preserved.
    """
    result = list(features)
    if feature not in result:
        result.append(feature)
    return result
