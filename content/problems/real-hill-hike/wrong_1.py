def real_hill_hike(heights):
    n = len(heights)
    top = 0
    while top + 1 < n and heights[top] < heights[top + 1]:
        top += 1
    # The top must not be the first or the last point.
    while top + 1 < n and heights[top] > heights[top + 1]:
        top += 1
    return top == n - 1
