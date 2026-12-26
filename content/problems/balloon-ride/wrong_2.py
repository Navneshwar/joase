def balloon_ride(changes):
    height = highest = 0
    for change in changes:
        height += change
        highest = max(highest, height)
    return max(changes, default=0)
