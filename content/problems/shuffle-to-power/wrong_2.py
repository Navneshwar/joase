def shuffle_to_power(n):
    digits = sorted(str(n))
    # Two numbers are shuffles of each other if their sorted digits are equal.
    return any(sorted(str(1 << i)) == digits for i in range(20))
