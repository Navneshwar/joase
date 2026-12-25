def lights_on(n):
    lamps = [0] * (n + 1)
    for number in range(1, n + 1):
        # Without its last digit, the number is one we already know.
        lamps[number] = lamps[number >> 1] + (number & 1)
    return lamps
