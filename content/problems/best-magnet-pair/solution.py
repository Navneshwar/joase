def best_magnet_pair(charges):
    high1 = high2 = -inf
    low1 = low2 = inf
    for charge in charges:
        if charge > high1:
            high1, high2 = charge, high1
        elif charge > high2:
            high2 = charge
        if charge < low1:
            low1, low2 = charge, low1
        elif charge < low2:
            low2 = charge
    # Two very negative charges also give a large product.
    return max(high1 * high2, low1 * low2)
