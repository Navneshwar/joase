def kth_even_sharing(n, k):
    small, large = [], []
    d = 1
    while d * d <= n:
        if n % d == 0:
            small.append(d)
            # The partner belongs to the large half.
            if d * d != n:
                large.append(n // d)
        d += 1
    divisors = small + large[::-1]
    return divisors[k - 1] if k <= len(divisors) else -1
