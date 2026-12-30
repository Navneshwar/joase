def two_square_gardens(area):
    a, b = 0, math.isqrt(area)
    while a <= b:
        total = a * a + b * b
        if total == area:
            return True
        if total < area:
            a += 1
        else:
            b -= 1
    return False
