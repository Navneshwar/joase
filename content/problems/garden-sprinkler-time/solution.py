def garden_sprinkler_time(starts, duration):
    if not starts:
        return 0
    total = 0
    for now, following in zip(starts, starts[1:]):
        # The next start cuts this time short.
        total += min(duration, following - now)
    return total + duration
