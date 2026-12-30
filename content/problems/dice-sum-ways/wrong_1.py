def dice_sum_ways(n, k, target):
    # ways[s] is the number of ways to get the sum s with the dice so far.
    ways = [1] + [0] * target
    for _ in range(n):
        new = [0] * (target + 1)
        for total in range(1, target + 1):
            new[total] = sum(ways[max(0, total - k + 1):total + 1]) % 1000000007
        ways = new
    return ways[target]
