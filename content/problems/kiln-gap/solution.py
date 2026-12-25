def kiln_gap(upper, lower):
    if not upper or not lower:
        return -1
    i = j = 0
    best = abs(upper[0] - lower[0])
    while i < len(upper) and j < len(lower):
        # A shared temperature is an exact match.
        if upper[i] == lower[j]:
            return 0
        best = min(best, abs(upper[i] - lower[j]))
        # Only warming the colder side can shrink this gap.
        if upper[i] < lower[j]:
            i += 1
        else:
            j += 1
    return best
