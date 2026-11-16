# BUG:PIL-006 off-by-one in total()

def total(xs):
    return sum(xs)  # BUG:PIL-006
