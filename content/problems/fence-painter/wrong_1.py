def fence_painter(fences, hours):
    speed = 1
    while sum((m + speed - 1) // speed for m in fences) > hours:
        speed += 1
    return speed
