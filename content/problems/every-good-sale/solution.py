def every_good_sale(prices):
    profit = 0
    for i in range(1, len(prices)):
        # A long rise is the same as many one-day rises.
        profit += max(0, prices[i] - prices[i - 1])
    return profit
