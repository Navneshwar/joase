def parcel_pairings(changes, ceiling):
    ordered = sorted(changes)
    left, right = 0, len(ordered) - 1
    pairs = 0
    while left < right:
        if ordered[left] + ordered[right] <= ceiling:
            # All partners between these pointers qualify with the left one.
            pairs += right - left
            left += 1
        else:
            right -= 1
    return pairs
