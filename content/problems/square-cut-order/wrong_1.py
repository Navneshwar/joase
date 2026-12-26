def square_cut_order(area):
    squares = [s*s for s in range(1, math.isqrt(area)+1)]
    best = [0] + [area]*area
    for square in squares:
        for total in range(area, square-1, -1):
            best[total] = min(best[total], 1+best[total-square])
    return best[area]
