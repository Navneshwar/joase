def rim_totals(counts):
    left = 0
    right = len(counts) - 1
    totals = []
    while left <= right:
        total = counts[left]
        if left <= right:
            total += counts[right]
        totals.append(total)
        left += 1
        right -= 1
    return totals
