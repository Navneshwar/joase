def lowest_in_every_run(levels):
    total = here = 0
    rising = []
    for level in levels:
        count = 1
        # Runs that end here and had a higher minimum now get this one.
        while rising and rising[-1][0] >= level:
            value, times = rising.pop()
            here -= value * times
            count += times
        rising.append((level, count))
        here += level * count
        # here is the sum of the minimums of all runs that end at this value.
        total += here
    return total
