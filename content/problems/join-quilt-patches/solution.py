def join_quilt_patches(quilt):
    n = len(quilt)
    labels = [[0] * n for _ in quilt]
    sizes = [0]
    
    def neighbours(row, col):
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            a, b = row + dr, col + dc
            if 0 <= a < n and 0 <= b < n:
                yield a, b
    
    for row in range(n):
        for col in range(n):
            if not quilt[row][col] or labels[row][col]:
                continue
            label = len(sizes)
            pending = [(row, col)]
            labels[row][col] = label
            size = 0
            while pending:
                a, b = pending.pop()
                size += 1
                for x, y in neighbours(a, b):
                    if quilt[x][y] and not labels[x][y]:
                        labels[x][y] = label
                        pending.append((x, y))
            sizes.append(size)
    
    best = max(sizes)
    for row in range(n):
        for col in range(n):
            if not quilt[row][col]:
                # Several sides may touch the same patch.
                touching = {labels[a][b] for a, b in neighbours(row, col)}
                best = max(best, 1 + sum(sizes[tag] for tag in touching))
    return best
