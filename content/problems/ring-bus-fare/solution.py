def ring_bus_fare(stops, path, start, goal):
    here, end = stops.index(start), stops.index(goal)
    metres = 0
    while here != end:
        here = (here + 1) % len(stops)
        # path[here] is the way that leads to this stop.
        metres += path[here]
    # Whole numbers only: this rounds up without a float.
    return (metres * 5 + 999) // 1000
