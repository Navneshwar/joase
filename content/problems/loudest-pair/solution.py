def loudest_pair(waves):
    best = 0
    for bit in range(30, -1, -1):
        fronts = {wave >> bit for wave in waves}
        # Try to get a 1 at this digit as well.
        wish = best * 2 + 1
        if any(front ^ wish in fronts for front in fronts):
            best = wish
        else:
            best *= 2
    return best
