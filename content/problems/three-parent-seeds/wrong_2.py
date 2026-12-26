def three_parent_seeds(n):
    a, b, c = 0, 1, 1
    for _ in range(n):
        # Move the three years on by one.
        a, b, c = b, c, a + b + c
    return c
