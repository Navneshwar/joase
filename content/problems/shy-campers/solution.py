def shy_campers(spots, tents):
    spots = sorted(spots)

    def fits(distance):
        placed, last = 1, spots[0]
        for spot in spots:
            if spot - last >= distance:
                placed += 1
                last = spot
        return placed >= tents

    low, high = 1, spots[-1] - spots[0]
    while low < high:
        # Round up, or low would stay where it is.
        middle = (low + high + 1) // 2
        if fits(middle):
            low = middle
        else:
            high = middle - 1
    return low
