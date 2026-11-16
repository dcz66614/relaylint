# BUG:HEL-001 off-by-one in total()

def total(xs):
    return sum(xs)  # BUG:HEL-001
