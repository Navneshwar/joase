def frog_on_river_stones(stones):
    # For each stone: the lengths of all jumps that can end there.
    jumps = {stone: set() for stone in stones}
    jumps[0].add(0)
    for stone in stones:
        for k in jumps[stone]:
            for size in (k - 1, k, k + 1):
                if size > 0 and stone + size in jumps:
                    jumps[stone + size].add(size)
    return bool(jumps[stones[-1]])
