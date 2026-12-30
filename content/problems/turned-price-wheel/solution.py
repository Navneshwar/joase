def turned_price_wheel(prices):
    low, high = 0, len(prices) - 1
    while low < high:
        middle = (low + high) // 2
        if prices[middle] > prices[high]:
            low = middle + 1
        elif prices[middle] < prices[high]:
            high = middle
        else:
            # Equal: we cannot tell the side, but one copy is enough.
            high -= 1
    return prices[low]
