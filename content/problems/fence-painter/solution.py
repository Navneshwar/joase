def fence_painter(fences, hours):
    def hours_at(speed):
        # Round up: a part of an hour still uses the whole hour.
        return sum((meters + speed - 1) // speed for meters in fences)

    low, high = 1, max(fences)
    while low < high:
        speed = (low + high) // 2
        if hours_at(speed) <= hours:
            high = speed
        else:
            low = speed + 1
    return low
