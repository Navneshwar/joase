def same_both_ways(n):
    n = abs(n)
    rest, turned = n, 0
    while rest:
        turned = turned * 10 + rest % 10
        rest //= 10
    return turned == n
