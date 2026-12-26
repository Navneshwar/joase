def gift_box_points(boxes):
    # Each level holds the points collected inside the current box.
    levels = [0]
    for bracket in boxes:
        if bracket == "(":
            levels.append(0)
        else:
            inside = levels.pop()
            levels[-1] += max(1, 2 * inside)
    return levels[0]
