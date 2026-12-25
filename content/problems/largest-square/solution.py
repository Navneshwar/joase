def largest_square(land):
    side = [0] * (len(land[0]) + 1)
    best = 0
    for row in land:
        corner = 0
        for x, field in enumerate(row, 1):
            above = side[x]
            # Limited by the squares above, to the left and diagonal.
            side[x] = min(above, side[x - 1], corner) + 1 if field else 0
            corner = above
            best = max(best, side[x])
    return best * best
