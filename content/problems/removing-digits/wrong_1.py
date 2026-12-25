def removing_digits(n):
    steps = [0] + [inf] * n
    for value in range(1, n + 1):
        for digit in str(value)[:1]:
            if digit != '0':
                steps[value] = min(steps[value], steps[value - int(digit)] + 1)
    return steps[n]
