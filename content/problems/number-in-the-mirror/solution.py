def number_in_the_mirror(n):
    sign = -1 if n < 0 else 1
    rest, turned = abs(n), 0
    while rest:
        turned = turned * 10 + rest % 10
        rest //= 10
    turned *= sign
    return turned if -2 ** 31 <= turned < 2 ** 31 else 0
