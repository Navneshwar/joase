def nearest_drain(tiles):
    rows, cols = len(tiles), len(tiles[0])
    def neighbors(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < rows and 0 <= b < cols:
                yield a, b
    distance = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for i in range(rows):
        for j in range(cols):
            if tiles[i][j] == 0:
                distance[i][j] = 0
                queue.append((i, j))
    while queue:
        i, j = queue.popleft()
        for a, b in neighbors(i, j):
            if distance[a][b] == -1:
                distance[a][b] = distance[i][j] + 1
                queue.append((a, b))
    return distance
