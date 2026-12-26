def closest_trio(weights, target):
    weights = sorted(weights)
    best = sum(weights[:3])
    for i in range(len(weights) - 2):
        left, right = i + 1, len(weights) - 1
        while left < right:
            total = weights[i] + weights[left] + weights[right]
            # Compare the distance first, then the smaller sum.
            if (abs(total - target), total) < (abs(best - target), best):
                best = total
            if total < target:
                left += 1
            else:
                right -= 1
    return best
