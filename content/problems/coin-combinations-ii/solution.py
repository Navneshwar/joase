def coin_combinations_ii(coins, x):
    ways = [1] + [0] * x
    # Coin by coin, so each mix is counted in one order only.
    for coin in coins:
        for total in range(coin, x + 1):
            ways[total] = (ways[total] + ways[total - coin]) % (10**9 + 7)
    return ways[x]
