def hiking_stretch(heights):
    best = up = down = 0
    for i in range(1, len(heights)):
        # A flat step, or going up after going down, ends the hill.
        if heights[i] == heights[i - 1] or (down and heights[i] > heights[i - 1]):
            up = down = 0
        if heights[i] > heights[i - 1]:
            up += 1
        elif heights[i] < heights[i - 1]:
            down += 1
        if up and down:
            best = max(best, up + down + 1)
    return best
