def robot_in_the_warehouse(commands, boxes):
    blocked = {(x, y) for x, y in boxes}
    x = y = farthest = 0
    dx, dy = 0, 1
    for command in commands:
        if command == -2:
            dx, dy = -dy, dx
        elif command == -1:
            dx, dy = dy, -dx
        else:
            for _ in range(command):
                if (x + dx, y + dy) in blocked:
                    break
                x, y = x + dx, y + dy
            farthest = max(farthest, x * x + y * y)
    return x * x + y * y
