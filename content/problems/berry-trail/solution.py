def berry_trail(tiles):
    rows, cols = len(tiles), len(tiles[0])
    def neighbors(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < rows and 0 <= b < cols:
                yield a, b
    def pick(i,j):
        berries = tiles[i][j]
        tiles[i][j] = 0
        extra = max((pick(a,b) for a,b in neighbors(i,j) if tiles[a][b]),default=0)
        tiles[i][j] = berries
        return berries+extra
    return max((pick(i,j) for i in range(rows) for j in range(cols) if tiles[i][j]),default=0)
