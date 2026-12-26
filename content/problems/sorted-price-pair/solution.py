def sorted_price_pair(prices, target):
    left, right = 0, len(prices) - 1
    while left < right:
        total = prices[left] + prices[right]
        if total == target:
            return [left + 1, right + 1]
        # Too little: only a dearer item on the left can help.
        if total < target:
            left += 1
        else:
            right -= 1
