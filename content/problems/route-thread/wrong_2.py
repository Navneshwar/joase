def route_thread(wanted, trail):
    needed = 0
    for sign in trail:
        if needed == len(wanted):
            break
        if sign in wanted:
            needed += 1
    return needed == len(wanted)
