def sorted_price_pair(prices, target):
    for i in range(len(prices)):
        if target - prices[i] in prices:
            return [i + 1, prices.index(target - prices[i]) + 1]
