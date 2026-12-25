def coin_combinations_ii(coins, x):
    ways = [1] + [0] * x
    # Coin by coin, so each mix is counted in one order only.
    for total in range(1, x + 1):
        for coin in [c for c in coins if c <= total]:
            ways[total] = (ways[total] + ways[total - coin]) % (10**9 + 7)
    return ways[x]
