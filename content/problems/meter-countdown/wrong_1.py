def meter_countdown(reading):
    ticks = 0
    while reading > 1:
        if reading % 2:
            reading -= 1
        else:
            reading //= 2
        ticks += 1
    return ticks
