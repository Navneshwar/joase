def wrong_places_in_line(heights):
    return sum(a > b for a, b in zip(heights, heights[1:]))
