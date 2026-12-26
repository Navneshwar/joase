def any_hill(trail):
    left, right = 0, len(trail) - 1
    while left < right:
        middle = (left + right) // 2
        # Walking uphill always leads to a hill.
        if trail[middle] < trail[middle + 1]:
            left = middle + 1
        else:
            right = middle - 1
    return left
