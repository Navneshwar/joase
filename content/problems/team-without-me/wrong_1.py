def team_without_me(power):
    result = [1] * len(power)
    left = 1
    for i in range(len(power)):
        result[i] = left
        left *= power[i]
    right = 1
    for i in range(len(power) - 1, -1, -1):
        # result[i] already holds everything to the left.
        right *= power[i]
        result[i] *= right
    return result
