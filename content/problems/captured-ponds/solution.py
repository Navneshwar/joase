def captured_ponds(chart):
    height, width = len(chart), len(chart[0])
    todo = [(y, x) for y in range(height) for x in range(width) if chart[y][x] == "O" and (y in (0, height - 1) or x in (0, width - 1))]
    safe = set(todo)
    while todo:
        y, x = todo.pop()
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < height and 0 <= b < width and chart[a][b] == "O" and (a, b) not in safe:
                safe.add((a, b))
                todo.append((a, b))
    return ["".join("O" if (y, x) in safe else "X" for x in range(width)) for y in range(height)]
