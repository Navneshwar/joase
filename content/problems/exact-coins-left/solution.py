def exact_coins_left(weights, target):
    possible = [True] + [False] * target
    for weight in weights:
        # From high to low, so that no stone is used twice.
        for total in range(target, weight - 1, -1):
            if possible[total - weight]:
                possible[total] = True
    return possible[target]
