def number_loves_divisors(n):
    if n == 1:
        return False
    total = 0
    d = 2
    while d * d <= n:
        if n % d == 0:
            total += d
            # The partner of d is a divisor too, but do not count a square root twice.
            if d * d != n:
                total += n // d
        d += 1
    return total == n
