def coin_combinations_i(coins, x):
    ways = [0] * (x + 1)
    for total in range(1, x + 1):
        for coin in coins:
            if coin <= total:
                ways[total] += ways[total - coin]
        ways[total] %= 10**9 + 7
    return ways[x]
