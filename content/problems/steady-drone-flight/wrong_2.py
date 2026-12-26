def steady_drone_flight(heights, limit):
    start = best = 0
    for end in range(len(heights)):
        if end and abs(heights[end] - heights[end - 1]) > limit:
            start = end
        best = max(best, end - start + 1)
    return best
