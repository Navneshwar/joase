def kiln_gap(upper, lower):
    if not upper or not lower:
        return -1
    i = j = 0
    best = 0
    while i < len(upper) and j < len(lower):
        if upper[i] == lower[j]:
            return 0
        best = min(best, abs(upper[i] - lower[j]))
        if upper[i] < lower[j]:
            i += 1
        else:
            j += 1
    return best
