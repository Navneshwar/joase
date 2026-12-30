def shortest_profit_days(profit, k):
    best, total, start = inf, 0, 0
    for end, value in enumerate(profit):
        total += value
        while total >= k and start <= end:
            best = min(best, end - start + 1)
            total -= profit[start]
            start += 1
    return best if best < inf else -1
