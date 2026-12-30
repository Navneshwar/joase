def richest_pirate(chests):
    richest = 0
    for pirate in chests:
        richest = max(richest, max(pirate))
    return richest
