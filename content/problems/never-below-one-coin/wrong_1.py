def never_below_one_coin(changes):
    total, lowest = 0, inf
    for change in changes:
        total += change
        lowest = min(lowest, total)
    # At the lowest point exactly 1 coin must be left.
    return 1 - lowest
