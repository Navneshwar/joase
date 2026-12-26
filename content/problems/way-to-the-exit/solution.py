def way_to_the_exit(plan):
    height, width = len(plan), len(plan[0])
    steps = [[-1 if field == -1 else 0 if field == 0 else -2 for field in row] for row in plan]
    # Start from all exits at once, so every room is reached from its nearest one.
    queue = deque((y, x) for y in range(height) for x in range(width) if plan[y][x] == 0)
    while queue:
        y, x = queue.popleft()
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < height and 0 <= b < width and steps[a][b] == -2:
                steps[a][b] = steps[y][x] + 1
                queue.append((a, b))
    return steps
