def first_free_locker(taken):
    n = len(taken)
    for i in range(n):
        # Put each number v at position v - 1.
        while 1 <= taken[i] <= n and taken[taken[i] - 1] != taken[i]:
            home = taken[i] - 1
            taken[i], taken[home] = taken[home], taken[i]
    for i in range(n):
        if taken[i] != i + 1:
            return i + 1
    return n + 1
