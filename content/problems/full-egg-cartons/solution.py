def full_egg_cartons(eggs, size):
    # first_day[rest] is the earliest day after which this rest was left.
    first_day = {0: -1}
    rest = 0
    for day, count in enumerate(eggs):
        rest = (rest + count) % size
        if rest not in first_day:
            first_day[rest] = day
        elif day - first_day[rest] >= 2:
            return True
    return False
