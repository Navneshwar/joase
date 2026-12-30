def neighboring_sizes(sizes):
    counts = collections.Counter(sizes)
    best = 0
    for size in counts:
        if size + 1 in counts:
            best = max(best, counts[size] + counts[size + 1])
    return best
