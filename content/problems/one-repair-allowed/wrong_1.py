def one_repair_allowed(heights):
    return sum(b < a for a, b in zip(heights, heights[1:])) <= 1
