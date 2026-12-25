def ferry_crates(weights):
    total = sum(weights)
    left = 0
    best_cut = 0
    best_gap = float("inf")
    for cut in range(1, len(weights)):
        left += weights[cut - 1]
        gap = abs(left - (total - left))
        if gap < best_gap:
            best_cut = cut - 1
            best_gap = gap
    return best_cut
