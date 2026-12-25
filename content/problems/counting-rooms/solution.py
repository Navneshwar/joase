def counting_rooms(grid):
    seen = set()
    rooms = 0
    for row in range(len(grid)):
        for column in range(len(grid[0])):
            if grid[row][column] == '#' or (row, column) in seen:
                continue
            rooms += 1
            # Walk through the whole room and mark it.
            todo = [(row, column)]
            seen.add((row, column))
            while todo:
                y, x = todo.pop()
                for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= a < len(grid) and 0 <= b < len(grid[0]) and grid[a][b] == '.' and (a, b) not in seen:
                        seen.add((a, b))
                        todo.append((a, b))
    return rooms
