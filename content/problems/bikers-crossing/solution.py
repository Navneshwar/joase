def bikers_crossing(riders):
    north = pairs = 0
    for direction in riders:
        if direction == 0:
            north += 1
        else:
            # This biker crosses everybody who rides north before them.
            pairs += north
    return pairs
