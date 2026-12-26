def robot_lawn_mower(program):
    x = y = 0
    dx, dy = 0, 1
    for step in program:
        if step == "G":
            x, y = x + dx, y + dy
        elif step == "L":
            dx, dy = -dy, dx
        else:
            dx, dy = dy, -dx
    # A new direction after one round bends the path back in the end.
    return (x, y) == (0, 0) or (dx, dy) != (0, 1)
