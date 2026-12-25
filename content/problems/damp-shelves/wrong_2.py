def damp_shelves(readings):
    positions = []
    for index, reading in enumerate(readings):
        if reading >= 6:
            positions.append(reading)
    return positions
