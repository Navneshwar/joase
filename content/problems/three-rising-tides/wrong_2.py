def three_rising_tides(tides):
    return any(a < b < c for a, b, c in zip(tides, tides[1:], tides[2:]))
