# BUG:HAR-016-B wrong multiplier in double_all()
def double_all(xs):
    return [x * 3 for x in xs]  # BUG:HAR-016-B
