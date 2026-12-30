def tiles_by_diagonal(floor):
    rows, columns = len(floor), len(floor[0])
    # On one diagonal the column minus the row is always the same.
    diagonals = [[] for _ in range(rows + columns - 1)]
    for r in range(rows):
        for c in range(columns):
            diagonals[c - r + rows - 1].append(floor[r][c])
    return diagonals[::-1]
