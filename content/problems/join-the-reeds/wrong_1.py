def join_the_reeds(tiles):
    rows, cols = len(tiles), len(tiles[0])
    def neighbors(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < rows and 0 <= b < cols:
                yield a, b
    first = next((i,j) for i in range(rows) for j in range(cols) if tiles[i][j])
    patch = {first}
    stack = [first]
    while stack:
        for a,b in neighbors(*stack.pop()):
            if tiles[a][b] and (a,b) not in patch:
                patch.add((a,b))
                stack.append((a,b))
    queue = deque((i,j,0) for i,j in patch)
    while queue:
        i,j,water = queue.popleft()
        for a,b in neighbors(i,j):
            if (a,b) not in patch:
                if tiles[a][b]:
                    return water+1
                patch.add((a,b))
                queue.append((a,b,water+1))
