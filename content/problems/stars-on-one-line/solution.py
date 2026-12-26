def stars_on_one_line(stars):
    if len(stars) < 3:
        return len(stars)
    best = 0
    for i, (x, y) in enumerate(stars):
        slopes = Counter()
        for a, b in stars[i + 1:]:
            dx, dy = a - x, b - y
            step = gcd(dx, dy)
            # One fixed sign, so that both directions give the same slope.
            if dx < 0 or (dx == 0 and dy < 0):
                step = -step
            slopes[dx // step, dy // step] += 1
        best = max(best, max(slopes.values(), default=0) + 1)
    return best
