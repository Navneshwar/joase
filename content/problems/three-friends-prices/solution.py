def three_friends_prices(a, b, c):
    a, b, c = sorted(a), sorted(b), sorted(c)
    i = j = k = 0
    best = None
    while i < len(a) and j < len(b) and k < len(c):
        trio = [a[i], b[j], c[k]]
        low = min(trio)
        gap = max(trio) - low
        if best is None or (gap, sum(trio)) < (best[0], sum(best[1])):
            best = (gap, trio)
        # Only a larger smallest price can make the gap smaller.
        if a[i] == low:
            i += 1
        elif b[j] == low:
            j += 1
        else:
            k += 1
    return sorted(best[1], reverse=True)
