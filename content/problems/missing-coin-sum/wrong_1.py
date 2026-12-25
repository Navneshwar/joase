def missing_coin_sum(coins):
    # Every sum below target can already be made.
    target = 1
    for coin in sorted(coins):
        if coin >= target:
            break
        target += coin
    return target
