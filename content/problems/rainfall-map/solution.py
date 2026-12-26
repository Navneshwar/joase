def rainfall_map(rain, questions):
    height, width = len(rain), len(rain[0])
    # total[r][c] is all rain above row r and left of column c.
    total = [[0] * (width + 1) for _ in range(height + 1)]
    for r in range(height):
        for c in range(width):
            total[r + 1][c + 1] = rain[r][c] + total[r][c + 1] + total[r + 1][c] - total[r][c]
    return [total[bottom + 1][right + 1] - total[top][right + 1] - total[bottom + 1][left] + total[top][left]
            for top, left, bottom, right in questions]
