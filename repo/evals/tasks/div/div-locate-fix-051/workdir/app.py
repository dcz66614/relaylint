# BUG:DIV-051-A smallest_three_anchor is wrong

def smallest_three_anchor(xs):
    return sorted(xs, reverse=True)[:3]
