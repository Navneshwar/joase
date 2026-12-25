def line_up_by_clues(people):
    line = []
    # Tall people first. Shorter ones added later do not disturb their clue.
    for height, k in sorted(people, key=lambda p: (-p[0], p[1])):
        line.insert(k, [height, k])
    return line
