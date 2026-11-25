# feature stub for HEL-048
# FEATURE:HEL-048
# ACCEPTANCE-1
# ACCEPTANCE-2


def add_feature(features, feature):
    """Add a feature once and return the updated collection."""
    if feature not in features:
        features.append(feature)
    return features
