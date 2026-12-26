def only_in_one_garden(first, second):
    a, b = set(first), set(second)
    return [sorted(a - b), sorted(b - a)]
