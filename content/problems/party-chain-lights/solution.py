def party_chain_lights(colours, seconds):
    total = 0
    # The most expensive light of the current group stays.
    keep = 0
    for i, time in enumerate(seconds):
        if i > 0 and colours[i] == colours[i - 1]:
            total += min(keep, time)
            keep = max(keep, time)
        else:
            keep = time
    return total
