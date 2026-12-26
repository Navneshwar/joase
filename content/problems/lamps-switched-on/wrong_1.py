def lamps_switched_on(panel):
    count = 0
    while panel > 1:
        count += panel % 2
        panel //= 2
    return count
