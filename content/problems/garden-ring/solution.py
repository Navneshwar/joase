def garden_ring(joy):
    best = high = joy[0]
    worst = low = joy[0]
    for value in joy[1:]:
        high = max(value, high + value)
        best = max(best, high)
        low = min(value, low + value)
        worst = min(worst, low)
    # All beds are bad: leaving out the worst run would leave nothing.
    if best < 0:
        return best
    return max(best, sum(joy) - worst)
