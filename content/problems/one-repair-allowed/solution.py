def one_repair_allowed(heights):
    heights = heights[:]
    repaired = False
    for i in range(1, len(heights)):
        if heights[i] < heights[i - 1]:
            if repaired:
                return False
            repaired = True
            # Lower the left one if possible, otherwise raise the right one.
            if i >= 2 and heights[i - 2] > heights[i]:
                heights[i] = heights[i - 1]
    return True
