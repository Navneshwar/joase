def shuffle_to_power(n):
    return any(set(str(1 << i)) == set(str(n)) for i in range(31))
