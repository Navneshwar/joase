def nearest_in_age(ages):
    ages = sorted(ages)
    total = 0
    for i in range(len(ages)):
        # After sorting, the nearest age is a direct neighbour.
        left = ages[i] - ages[i - 1] if i > 0 else inf
        right = ages[i + 1] - ages[i] if i < len(ages) - 1 else inf
        total += min(left, right)
    return total
