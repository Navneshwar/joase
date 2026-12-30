def equal_backpacks(weights, k):
    if sum(weights) % k:
        return False
    goal, bags = sum(weights) // k, [0] * k
    for w in sorted(weights, reverse=True):
        b = next((b for b in range(k) if bags[b] + w <= goal), None)
        if b is None:
            return False
        bags[b] += w
    return True
