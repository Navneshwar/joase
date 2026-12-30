def tip_the_toy_box(box):
    rows = []
    for row in box:
        row = row[:]
        # Falling down after the turn is the same as rolling to the right now.
        free = len(row) - 1
        for i in range(len(row) - 1, -1, -1):
            if row[i] == "*":
                free = i - 1
            elif row[i] == "#":
                row[i], row[free] = ".", "#"
                free -= 1
        rows.append(row)
    return [list(column) for column in zip(*rows[::-1])]
