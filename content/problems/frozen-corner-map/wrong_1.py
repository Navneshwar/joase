def frozen_corner_map(grid):
    cold = 0
    column = len(grid[0]) - 1
    for row in grid:
        # Further down, the first negative value can only move to the left.
        while column >= 0 and row[column] <= 0:
            column -= 1
        cold += len(row) - 1 - column
    return cold
