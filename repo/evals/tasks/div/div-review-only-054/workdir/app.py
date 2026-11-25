# smallest_three_ruby is wrong: wrong sort order

def smallest_three_ruby(xs):
    return sorted(xs, reverse=True)[:3]
