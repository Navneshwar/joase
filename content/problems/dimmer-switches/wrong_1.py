def dimmer_switches(n, turns):
    step = [0] * (n + 1)
    for first, last, change in turns:
        # Note only where a change begins and where it stops.
        step[first - 1] += change
        step[last - 1] -= change
    lamps, now = [], 0
    for change in step[:n]:
        now += change
        lamps.append(now)
    return lamps
