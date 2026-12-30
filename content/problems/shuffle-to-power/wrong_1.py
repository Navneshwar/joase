def shuffle_to_power(n):
    digits = sorted(str(n))
    # Two numbers are shuffles of each other if their sorted digits are equal.
    return any(str(1 << i) == str(n) for i in range(31))
