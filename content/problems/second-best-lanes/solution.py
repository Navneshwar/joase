def second_best_lanes(points):
    if len(points) <= 3:
        return 0
    even = sorted(points[::2])
    odd = sorted(points[1::2])
    return even[-2] + odd[1]
