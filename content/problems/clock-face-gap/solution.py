def clock_face_gap(marks):
    seen = [False] * 1440
    for mark in marks:
        hour, minute = map(int, mark.split(":"))
        tick = 60 * hour + minute
        if seen[tick]:
            return 0
        seen[tick] = True
    ticks = [i for i in range(1440) if seen[i]]
    best = ticks[0] + 1440 - ticks[-1]
    for i in range(1, len(ticks)):
        best = min(best, ticks[i] - ticks[i - 1])
    return best
