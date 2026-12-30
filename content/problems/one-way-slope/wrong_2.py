def one_way_slope(heights):
    longest = up = down = 1
    for before, now in zip(heights, heights[1:]):
        up = up + 1 if now >= before else 1
        down = down + 1 if now < before else 1
        longest = max(longest, up, down)
    return longest
