def fence_painter(fences, hours):
    low, high = 1, max(fences)
    while low < high:
        speed = (low + high) // 2
        if sum(fences) <= hours * speed:
            high = speed
        else:
            low = speed + 1
    return low
