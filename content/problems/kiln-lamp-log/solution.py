def kiln_lamp_log(log, goal):
    counts = {0: 1}
    lit = total = 0
    for minute in log:
        lit += minute
        # Each matching earlier prefix supplies one starting point.
        total += counts.get(lit - goal, 0)
        counts[lit] = counts.get(lit, 0) + 1
    return total
