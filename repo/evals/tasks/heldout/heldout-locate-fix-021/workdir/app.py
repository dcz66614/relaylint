# BUG:HEL-021 off-by-one in total()

def total(xs):
    return sum(xs)  # BUG:HEL-021
