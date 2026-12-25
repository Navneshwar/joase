def ink_meter(changes):
    reading = 1
    history = []
    for change in changes:
        reading += change
        history.append(reading)
    return history
