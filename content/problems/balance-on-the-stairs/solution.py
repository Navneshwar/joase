def balance_on_the_stairs(n):
    total = n * (n + 1) // 2
    low, high = 1, n
    while low < high:
        x = (low + high) // 2
        if x * x < total:
            low = x + 1
        else:
            high = x
    # Both sums are equal exactly when x * x is the total.
    return low if low * low == total else -1
