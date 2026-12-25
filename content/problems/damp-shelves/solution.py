def damp_shelves(readings):
    positions = []
    # Each reading has a shelf number, starting at zero.
    for index, reading in enumerate(readings):
        if reading >= 6:
            # Save the location so the caretaker can find it.
            positions.append(index)
    return positions
