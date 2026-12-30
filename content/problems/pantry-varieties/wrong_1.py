def pantry_varieties(labels, k):
    counts = collections.Counter(labels)
    remaining = len(counts)
    for cost in sorted(counts.values()):
        if cost >= k:
            break
        k -= cost
        remaining -= 1
    return remaining
