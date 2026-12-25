def rim_totals(counts):
    left = 0
    right = len(counts) - 1
    totals = []
    while left <= right:
        # Start with one cup so a lone center is counted once.
        total = counts[left]
        if left != right:
            total += counts[right]
        totals.append(total)
        # Peel off the completed layer.
        left += 1
        right -= 1
    return totals
