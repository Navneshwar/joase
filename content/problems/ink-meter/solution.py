def ink_meter(changes):
    reading = 0
    history = []
    # Each change adds to the reading already on the meter.
    for change in changes:
        reading += change
        # Keep a snapshot after applying the change.
        history.append(reading)
    return history
