def tile_tolls(tolls):
    if not tolls:
        return 0
    cost = [inf] * len(tolls[0])
    cost[0] = tolls[0][0]
    for row in tolls:
        for j, toll in enumerate(row):
            left = cost[j-1] if j else inf
            cost[j] = toll + min(cost[j], left)
    return cost[-1]
