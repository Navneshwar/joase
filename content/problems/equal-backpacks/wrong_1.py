def equal_backpacks(weights, k):
    return sum(weights) % k == 0 and max(weights) <= sum(weights) // k
