def ferry_crates(weights):
    total = sum(weights)
    left = 0
    best_cut = 0
    best_gap = float("inf")
    # Leave at least one crate on the right.
    for cut in range(1, len(weights)):
        left += weights[cut - 1]
        gap = abs(left - (total - left))
        # Keeping the old cut on ties favors the smaller group.
        if gap < best_gap:
            best_cut = cut
            best_gap = gap
    return best_cut
