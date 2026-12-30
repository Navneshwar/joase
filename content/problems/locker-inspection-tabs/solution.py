def locker_inspection_tabs(n):
    # Only square numbers have an unpaired divisor.
    low, high = 0, n
    while low < high:
        middle = (low + high + 1) // 2
        if middle * middle <= n:
            low = middle
        else:
            high = middle - 1
    return low
