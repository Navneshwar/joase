def rows_become_columns(grid):
    return [[row[c] for row in grid] for c in range(len(grid[0]))]
