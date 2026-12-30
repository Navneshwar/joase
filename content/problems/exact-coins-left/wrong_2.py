def exact_coins_left(weights, target):
    for weight in sorted(weights, reverse=True):
        if weight <= target:
            target -= weight
    return target == 0
