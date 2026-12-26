def lamps_switched_on(panel):
    count = 0
    while panel:
        # This removes exactly the lowest 1.
        panel &= panel - 1
        count += 1
    return count
