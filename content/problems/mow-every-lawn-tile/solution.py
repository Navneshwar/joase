def mow_every_lawn_tile(yard):
    rows, columns = len(yard), len(yard[0])
    fields = [(r, c) for r in range(rows) for c in range(columns)]
    start = next(p for p in fields if yard[p[0]][p[1]] == 1)
    grass = sum(yard[r][c] == 0 for r, c in fields)
    def walk(r, c, left):
        if not (0 <= r < rows and 0 <= c < columns) or yard[r][c] == -1:
            return 0
        if yard[r][c] == 2:
            return int(left == 0)
        old = yard[r][c]
        # Block this field while we go on, and free it afterwards.
        yard[r][c] = -1
        left -= old == 0
        ways = walk(r + 1, c, left) + walk(r - 1, c, left) + walk(r, c + 1, left) + walk(r, c - 1, left)
        yard[r][c] = old
        return ways
    return walk(*start, grass)
