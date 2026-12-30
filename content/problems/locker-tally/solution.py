def locker_tally(keys):
    tally = [0] * len(keys)
    for number in keys:
        # Locker 1 is counted at index 0.
        tally[number - 1] += 1
    return tally
