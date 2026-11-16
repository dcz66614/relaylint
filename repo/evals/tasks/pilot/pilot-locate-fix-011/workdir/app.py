# BUG:PIL-011 off-by-one in total()

def total(xs):
    return sum(xs)  # BUG:PIL-011
