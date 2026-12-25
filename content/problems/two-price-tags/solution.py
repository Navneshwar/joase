def two_price_tags(prices, gift):
    seen = {}
    for i, price in enumerate(prices):
        # Has the partner of this price come by already?
        if gift - price in seen:
            return [seen[gift - price], i]
        seen[price] = i
