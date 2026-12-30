def exact_dye_range(dyes, low, high):
    outside = last_low = last_high = -1
    total = 0
    for end, dye in enumerate(dyes):
        if dye < low or dye > high:
            outside = end
        if dye == low:
            last_low = end
        if dye == high:
            last_high = end
        # Start after the last outsider and include both latest endpoints.
        total += max(0, min(last_low, last_high) - outside)
    return total
