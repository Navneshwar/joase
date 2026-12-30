def no_two_same_prices(prices):
    steps = 0
    lowest_free = -inf
    for price in sorted(prices):
        # Every price below this value is taken or no longer needed.
        final = max(price, lowest_free)
        steps += final - price
        lowest_free = final + 1
    return steps
