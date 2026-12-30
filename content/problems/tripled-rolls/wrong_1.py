def tripled_rolls(reading):
    if reading <= 1:
        return False
    while reading % 3 == 0:
        reading //= 3
    return reading == 1
