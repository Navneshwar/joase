def eight_lines_of_sight(castle, x):
    rows, columns = len(castle), len(castle[0])
    directions = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    for r in range(1, rows - 1):
        for c in range(1, columns - 1):
            if castle[r][c] == x:
                last = []
                for down, right in directions:
                    a, b = r, c
                    # Walk on while the next step is still on the map.
                    while 0 <= a + down < rows and 0 <= b + right < columns:
                        a, b = a + down, b + right
                    last.append(castle[a][b])
                return last
    return [-1]
