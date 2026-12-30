def kiln_day_peaks(heat, days):
    n = len(heat)
    if days > n:
        return -1
    previous = [0] + [float("inf")] * n
    for day in range(1, days + 1):
        current = [float("inf")] * (n + 1)
        for end in range(day, n + 1):
            peak = 0
            # Try every possible first batch of the final day.
            for start in range(end - 1, day - 2, -1):
                peak = max(peak, heat[start])
                current[end] = min(current[end], previous[start] + peak)
        previous = current
    return previous[n]
