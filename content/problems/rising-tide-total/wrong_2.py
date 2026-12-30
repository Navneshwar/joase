def rising_tide_total(tides):
    best = total = tides[0]
    for before, now in zip(tides, tides[1:]):
        # Go on, or start a new stretch here.
        total = total + now if now > before else now
        best = max(best, total)
    return total
