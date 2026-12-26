def three_rising_tides(tides):
    low = middle = inf
    for height in tides:
        if height <= low:
            low = height
        elif height <= middle:
            # Some lower day came before this one.
            middle = height
        else:
            return True
    return False
