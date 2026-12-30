def hungry_monkeys(n, m, p, k, j):
    fed = m // k + p // j
    # One more monkey takes the rest of both piles.
    fed += (m % k > 0) + (p % j > 0)
    return max(0, n - fed)
