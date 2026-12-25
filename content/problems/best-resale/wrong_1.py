def best_resale(prices):
    lowest, best = prices[0], 0
    for price in prices:
        best = max(best, price - lowest)
        lowest = min(lowest, price)
    return max(prices) - min(prices)
