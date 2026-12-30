def climb_between_photos(heights):
    best = -1
    lowest = heights[0]
    for height in heights[1:]:
        if height >= lowest:
            best = max(best, height - lowest)
        lowest = min(lowest, height)
    return best
