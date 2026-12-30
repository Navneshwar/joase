def shortest_profit_days(profit, k):
    shortest = inf
    total = 0
    # Pairs of (sum before the day, day), with rising sums.
    starts = deque([(0, 0)])
    for day, value in enumerate(profit, 1):
        total += value
        while starts and total - starts[0][0] >= k:
            shortest = min(shortest, day - starts.popleft()[1])
        # A later start with a smaller sum is always better.
        while starts and starts[-1][0] >= total:
            starts.pop()
        starts.append((total, day))
    return shortest if shortest < inf else -1
