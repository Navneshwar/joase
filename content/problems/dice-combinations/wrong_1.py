def dice_combinations(n):
    ways = [1]
    for total in range(1, n + 1):
        # The last throw was 1 to 6.
        ways.append(sum(ways[-5:]) % (10**9 + 7))
    return ways[n]
