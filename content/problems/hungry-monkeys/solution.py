def hungry_monkeys(n, m, p, k, j):
    fed = m // k + p // j
    # One more monkey takes the rest of both piles.
    if m % k or p % j:
        fed += 1
    return max(0, n - fed)
