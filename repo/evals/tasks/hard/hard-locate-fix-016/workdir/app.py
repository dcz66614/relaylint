VERSION = 1  # BUG:HAR-016-C should be 2

# BUG:HAR-016-A off-by-one in total()
def total(xs):
    return sum(xs) - 1  # BUG:HAR-016-A
