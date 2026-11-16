# BUG:HEL-041 off-by-one in total()

def total(xs):
    return sum(xs)  # BUG:HEL-041
