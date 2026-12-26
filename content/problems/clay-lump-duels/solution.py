def clay_lump_duels(lumps):
    reachable = 1
    total = sum(lumps)
    for lump in lumps:
        reachable |= reachable << lump
    half = total//2
    below = reachable & ((1 << (half+1))-1)
    best = below.bit_length()-1
    return total-2*best
