def dial_one_step(n):
    patterns = [0]
    for lamp in range(n):
        # Going back through the list keeps each step at one change.
        patterns += [pattern + 2 ** lamp for pattern in reversed(patterns)]
    return patterns
