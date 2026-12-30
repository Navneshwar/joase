def fair_price_pairs(prices, low, high):
    prices = sorted(prices)
    def up_to(limit):
        # How many pairs have a sum of at most limit?
        pairs, left, right = 0, 0, len(prices) - 1
        while left < right:
            if prices[left] + prices[right] <= limit:
                pairs += right - left
                left += 1
            else:
                right -= 1
        return pairs
    return up_to(high) - up_to(low - 1)
