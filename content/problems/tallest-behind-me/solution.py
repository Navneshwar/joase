def tallest_behind_me(heights):
    result = heights[:]
    tallest = -1
    for i in range(len(heights) - 1, -1, -1):
        # First write the old maximum, then take the own height into account.
        result[i] = tallest
        tallest = max(tallest, heights[i])
    return result
