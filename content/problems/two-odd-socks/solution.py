def two_odd_socks(socks):
    both = 0
    for sock in socks:
        both ^= sock
    # The lowest 1 in both is a digit where the two numbers differ.
    split = both & -both
    first = 0
    for sock in socks:
        if sock & split:
            first ^= sock
    return sorted([first, both ^ first])
