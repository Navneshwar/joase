def diagonal_maze(maze):
    n = len(maze)
    if maze[0][0] or maze[-1][-1]:
        return -1
    maze[0][0] = 1
    row, length = [(0, 0)], 1
    while row:
        following = []
        for y, x in row:
            if y == x == n - 1:
                return length
            for a in (y - 1, y, y + 1):
                for b in (x - 1, x, x + 1):
                    if 0 <= a < n and 0 <= b < n and maze[a][b] == 0:
                        maze[a][b] = 1
                        following.append((a, b))
        row, length = following, length + 1
    return -1
