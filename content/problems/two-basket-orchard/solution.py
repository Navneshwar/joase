def two_basket_orchard(trees):
    count = Counter()
    start = best = 0
    for end, kind in enumerate(trees):
        count[kind] += 1
        while len(count) > 2:
            left = trees[start]
            count[left] -= 1
            # Remove an empty kind, or len(count) stays too large.
            if count[left] == 0:
                del count[left]
            start += 1
        best = max(best, end - start + 1)
    return best
