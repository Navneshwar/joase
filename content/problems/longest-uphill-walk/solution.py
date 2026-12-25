def longest_uphill_walk(land):
    height, width = len(land), len(land[0])
    fields = sorted((land[y][x], y, x) for y in range(height) for x in range(width))
    longest = [[1] * width for _ in range(height)]
    # From high to low: all higher neighbours are finished already.
    for value, y, x in reversed(fields):
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < height and 0 <= b < width and land[a][b] > value:
                longest[y][x] = max(longest[y][x], longest[a][b] + 1)
    return max(max(row) for row in longest)
