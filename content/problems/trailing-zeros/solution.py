def trailing_zeros(n):
    zeros = 0
    while n:
        # 25 brings two fives, 125 three.
        n //= 5
        zeros += n
    return zeros
