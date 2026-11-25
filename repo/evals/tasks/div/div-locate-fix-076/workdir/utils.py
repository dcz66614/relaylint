# BUG:DIV-076-B clamp_feather is wrong

def clamp_feather(x):
    return max(0, min(5, x))
