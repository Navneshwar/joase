def ribbon_cutting_sale(price):
    n = len(price) - 1
    # best[k] is the most money for a ribbon of k metres.
    best = [0] * (n + 1)
    for length in range(1, n + 1):
        for piece in range(1, length + 1):
            best[length] = max(best[length], price[piece] + best[length - piece])
    return best[n]
