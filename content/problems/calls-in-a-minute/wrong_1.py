def calls_in_a_minute(times):
    recent = deque()
    counts = []
    for time in times:
        recent.append(time)
        # Whoever came first also leaves first.
        while recent[0] <= time - 60:
            recent.popleft()
        counts.append(len(recent))
    return counts
