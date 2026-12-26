def missing_seat_number(taken, k):
    left, right = 0, len(taken)
    while left < right:
        middle = (left + right) // 2
        # Without gaps, seat number middle + 1 would stand here.
        free_before = taken[middle] - (middle + 1)
        if free_before >= k:
            right = middle
        else:
            left = middle + 1
    return left + k
