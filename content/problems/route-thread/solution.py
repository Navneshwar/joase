def route_thread(wanted, trail):
    needed = 0
    for sign in trail:
        # After the last match there is no next letter to read.
        if needed == len(wanted):
            break
        if sign == wanted[needed]:
            needed += 1
    # A partial route still has missing signs.
    return needed == len(wanted)
