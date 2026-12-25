def grid_paths_i(grid):
    ways = [0] * len(grid)
    ways[0] = 1
    for row in grid:
        for column, square in enumerate(row):
            if square == '*':
                ways[column] = 0
            elif column:
                # From above plus from the left.
                ways[column] = (ways[column] + ways[column - 1]) % (10**9 + 7)
    return ways[-1]
