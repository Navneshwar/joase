def ring_bus_fare(stops, path, start, goal):
    here, end = stops.index(start), stops.index(goal)
    metres = 0
    while here != end:
        metres += path[here]
        here = (here + 1) % len(stops)
    return (metres * 5 + 999) // 1000
