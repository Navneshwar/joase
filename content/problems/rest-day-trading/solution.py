def rest_day_trading(prices):
    own, sold, rest = -inf, 0, 0
    for price in prices:
        # Buy only after a day of rest.
        own, sold, rest = max(own, rest - price), own + price, max(rest, sold)
    return max(sold, rest)
