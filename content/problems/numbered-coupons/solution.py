def numbered_coupons(coupons):
    counts = Counter(coupons)
    previous = None
    older = best = 0
    for value in sorted(counts):
        base = older if previous == value-1 else best
        older, best = best, max(best, base + value*counts[value])
        previous = value
    return best
