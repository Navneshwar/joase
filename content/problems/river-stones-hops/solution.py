def river_stones_hops(power):
    hops = end = farthest = 0
    for i in range(len(power) - 1):
        farthest = max(farthest, i + power[i])
        if i == end:
            # Everything that this many hops can reach is used up.
            if farthest == i:
                return -1
            hops += 1
            end = farthest
    return hops
