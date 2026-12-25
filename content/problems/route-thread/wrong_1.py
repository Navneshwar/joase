def route_thread(wanted, trail):
    needed = 0
    for sign in trail:
        if needed == len(wanted) - 1:
            break
        if sign == wanted[needed]:
            needed += 1
    return needed == len(wanted)
