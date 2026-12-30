def balanced_lift_pairs(weights):
    weights = sorted(weights)
    # The heaviest box goes with the lightest one.
    return max(weights[i] + weights[-1 - i] for i in range(len(weights) // 2))
