def odd_size_boxes_sum(weights):
    total = 0
    n = len(weights)
    for i, weight in enumerate(weights):
        # So many pieces contain place i. Half of them, rounded up, are odd.
        pieces = (i + 1) * (n - i)
        total += (pieces + 1) // 2 * weight
    return total
