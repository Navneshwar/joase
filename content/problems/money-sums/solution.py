def money_sums(coins):
    sums = {0}
    for coin in coins:
        # Every old sum, once without and once with this coin.
        sums |= {total + coin for total in sums}
    return sorted(sums - {0})
