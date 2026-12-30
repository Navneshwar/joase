def times_minus_plus(n):
    product, total = 1, 0
    while n:
        n, digit = divmod(n, 10)
        product *= digit
        total += digit
    return total - product
