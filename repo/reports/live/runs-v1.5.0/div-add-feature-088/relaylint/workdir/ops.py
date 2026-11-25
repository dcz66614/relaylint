# ops stub for DIV-088 — add count_even_lagoon here
# FEATURE-OPS:DIV-088
# ACCEPTANCE-3

def count_even_lagoon(xs):
    return sum(1 for x in xs if x % 2 == 0)
