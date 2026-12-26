def gentle_trolley(tiles):
    rows, cols = len(tiles), len(tiles[0])
    def neighbors(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < rows and 0 <= b < cols:
                yield a, b
    queue = [(0, 0, 0)]
    settled = set()
    while queue:
        cost, i, j = heappop(queue)
        if (i, j) in settled:
            continue
        if (i, j) == (rows-1, cols-1):
            return cost
        settled.add((i, j))
        for a, b in neighbors(i, j):
            if (a, b) not in settled:
                heappush(queue, (max(cost, abs(tiles[i][j] - tiles[a][b])), a, b))
