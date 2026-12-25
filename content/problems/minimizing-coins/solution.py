def minimizing_coins(coins, x):
    fewest = [0] + [inf] * x
    for total in range(1, x + 1):
        for coin in coins:
            if coin <= total:
                fewest[total] = min(fewest[total], fewest[total - coin] + 1)
    return fewest[x] if fewest[x] < inf else -1
