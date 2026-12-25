def subarray_sums_ii(numbers, target):
    seen = {0: 1}
    total = count = 0
    for value in numbers:
        total += value
        # An earlier prefix of total - target ends just before a match.
        count += seen.get(total - target, 0)
        seen[total] = seen.get(total, 0) + 1
    return count
