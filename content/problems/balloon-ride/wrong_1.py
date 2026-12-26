def balloon_ride(changes):
    height = 0
    highest = -inf
    for change in changes:
        height += change
        highest = max(highest, height)
    return highest
