def seesaw_differences(weights):
    left, right = 0, sum(weights)
    result = []
    for weight in weights:
        right -= weight
        result.append(abs(left - right))
        # Only now does this weight belong to the left side.
        left += weight
    return result
