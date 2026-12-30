def balance_on_the_stairs(n):
    return next((x for x in range(1, n + 1) if sum(range(1, x)) == sum(range(x, n + 1))), -1)
