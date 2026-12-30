def counter_calendar(n):
    current, following = 0, 1
    for day in range(n):
        current, following = following, current + following
    return following
