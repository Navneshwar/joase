def only_in_one_garden(first, second):
    return [sorted(v for v in first if v not in second), sorted(v for v in second if v not in first)]
