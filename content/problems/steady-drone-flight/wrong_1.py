def steady_drone_flight(heights, limit):
    high, low = deque(), deque()
    start = best = 0
    for end, height in enumerate(heights):
        # high stays falling and low stays rising, so their fronts are the extremes.
        while high and heights[high[-1]] < height:
            high.pop()
        while low and heights[low[-1]] > height:
            low.pop()
        high.append(end)
        low.append(end)
        while heights[high[0]] - heights[low[0]] >= limit and start < end:
            start += 1
            if high[0] < start:
                high.popleft()
            if low[0] < start:
                low.popleft()
        best = max(best, end - start + 1)
    return best
