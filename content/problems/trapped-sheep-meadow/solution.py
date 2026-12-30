def trapped_sheep_meadow(land):
    rows, columns = len(land), len(land[0])
    land = [row[:] for row in land]
    edge = [(i, j) for i in range(rows) for j in range(columns) if i in (0, rows - 1) or j in (0, columns - 1)]
    # Turn all land that is connected with the edge into water.
    stack = [(i, j) for i, j in edge if land[i][j]]
    while stack:
        i, j = stack.pop()
        if 0 <= i < rows and 0 <= j < columns and land[i][j]:
            land[i][j] = 0
            stack += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    return sum(map(sum, land))
