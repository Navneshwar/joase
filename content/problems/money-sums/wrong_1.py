def money_sums(coins):
    sums = {0}
    for coin in coins:
        # Every old sum, once without and once with this coin.
        sums |= {coin}
    return sorted(sums - {0})
