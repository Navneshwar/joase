def balanced_lift_pairs(weights):
    weights = sorted(weights)
    return weights[-1] + weights[-2]
