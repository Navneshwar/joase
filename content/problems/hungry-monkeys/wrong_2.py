def hungry_monkeys(n, m, p, k, j):
    fed = m // k + p // j
    # One more monkey takes the rest of both piles.
    return max(0, n - fed)
