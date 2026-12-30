def kth_cheapest(prices, k):
    different = sorted(set(prices))
    return different[min(k, len(different)) - 1]
