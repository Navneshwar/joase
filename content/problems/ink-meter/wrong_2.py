def ink_meter(changes):
    reading = 0
    history = []
    for change in changes:
        reading += change
        history.append(change)
    return history
