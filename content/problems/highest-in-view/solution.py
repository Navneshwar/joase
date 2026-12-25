def highest_in_view(heights, k):
    waiting = deque()
    highest = []
    for i, height in enumerate(heights):
        # A lower hill that is further left will never be the highest again.
        while waiting and heights[waiting[-1]] <= height:
            waiting.pop()
        waiting.append(i)
        if waiting[0] <= i - k:
            waiting.popleft()
        if i >= k - 1:
            highest.append(heights[waiting[0]])
    return highest
