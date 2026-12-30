def quiet_bench_seat(places):
    taken = [i for i, person in enumerate(places) if person]
    # At both ends you can sit right at the edge.
    best = max(taken[0], len(places) - 1 - taken[-1])
    for left, right in zip(taken, taken[1:]):
        best = max(best, (right - left) // 2)
    return best
