def two_diaries_rising(a, b):
    # ends[j] is the longest fitting row that ends with b[j].
    ends = [0] * len(b)
    for x in a:
        before = 0
        for j, y in enumerate(b):
            if x == y:
                ends[j] = max(ends[j], before + 1)
            elif y < x:
                before = max(before, ends[j])
    return ends[-1] if ends else 0
