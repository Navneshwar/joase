def weird_algorithm(n):
    values = [n]
    while n != 1:
        n = 3 * n + 1 if n % 2 else n // 2
        values.append(n)
    return values
