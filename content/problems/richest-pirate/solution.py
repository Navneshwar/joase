def richest_pirate(chests):
    richest = 0
    for pirate in chests:
        richest = max(richest, sum(pirate))
    return richest
