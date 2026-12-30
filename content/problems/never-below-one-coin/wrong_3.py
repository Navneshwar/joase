def never_below_one_coin(changes):
    return max(1, 1 - sum(changes))
