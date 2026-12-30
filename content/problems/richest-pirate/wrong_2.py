def richest_pirate(chests):
    return max(map(sum, zip(*chests)))
