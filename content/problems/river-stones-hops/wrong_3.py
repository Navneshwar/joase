def river_stones_hops(power):
    i = hops = 0
    while i < len(power) - 1:
        if power[i] == 0:
            return -1
        i += power[i]
        hops += 1
    return hops
