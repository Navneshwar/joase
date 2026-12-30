def closest_price_pairs(prices):
    prices = sorted(prices)
    smallest = min(b - a for a, b in zip(prices, prices[1:]))
    # The closest prices are neighbours in sorted order.
    return [[a, b] for a, b in zip(prices, prices[1:]) if b - a == smallest][:1]
