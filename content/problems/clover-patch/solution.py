def clover_patch(tiles):
    rows, cols = len(tiles), len(tiles[0])
    def neighbors(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < rows and 0 <= b < cols:
                yield a, b
    seen = set()
    largest = 0
    for i in range(rows):
        for j in range(cols):
            if not tiles[i][j] or (i, j) in seen:
                continue
            pending = [(i, j)]
            seen.add((i, j))
            area = 0
            while pending:
                cell = pending.pop()
                area += 1
                for a, b in neighbors(*cell):
                    if tiles[a][b] and (a, b) not in seen:
                        seen.add((a, b))
                        pending.append((a, b))
            largest = max(largest, area)
    return largest
