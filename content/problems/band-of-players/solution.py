def band_of_players(loud, skill, size):
    band = []
    total = best = 0
    # From high to low skill: the newest member always has the lowest one.
    for s, volume in sorted(zip(skill, loud), reverse=True):
        heappush(band, volume)
        total += volume
        if len(band) > size:
            total -= heappop(band)
        if len(band) == size:
            best = max(best, total * s)
    return best
