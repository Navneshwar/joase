def same_both_ways(n):
    if n < 0:
        return False
    rest, turned = n, 0
    while rest:
        turned = turned * 10 + rest % 10
        rest //= 10
    return turned == rest
