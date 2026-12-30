def shortest_bead_strip(beads):
    counts = {}
    first = {}
    degree = best = 0
    for i, color in enumerate(beads):
        first.setdefault(color, i)
        counts[color] = counts.get(color, 0) + 1
        width = i - first[color] + 1
        if counts[color] > degree:
            degree = counts[color]
            best = width
        elif counts[color] == degree:
            best = min(best, width)
    return best
