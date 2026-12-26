def two_offices(fares):
    # Those who save the most by going to A come first.
    fares = sorted(fares, key=lambda fare: fare[0] - fare[1])
    half = len(fares) // 2
    return sum(a for a, _ in fares[:half]) + sum(b for _, b in fares[half:])
