def limited_market_days(prices, limit):
    cash = [0]*(limit+1)
    held = [-inf]*(limit+1)
    for price in prices:
        for k in range(limit,0,-1):
            cash[k] = max(cash[k], held[k]+price)
            held[k] = max(held[k], cash[k-1]-price)
    return cash[limit]
