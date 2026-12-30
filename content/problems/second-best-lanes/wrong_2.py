def second_best_lanes(points):
    even = sorted(points[::2])
    odd = sorted(points[1::2])
    return even[-2] + odd[1]
