def islands_on_old_map(old, new):
    rows, columns = len(new), len(new[0])
    new = [row[:] for row in new]
    found = 0
    for start in product(range(rows), range(columns)):
        if new[start[0]][start[1]] == 0:
            continue
        stack, inside = [start], True
        new[start[0]][start[1]] = 0
        while stack:
            r, c = stack.pop()
            # Go on even after a miss, so that the whole island is marked.
            if old[r][c] == 0:
                inside = False
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < rows and 0 <= b < columns and new[a][b]:
                    new[a][b] = 0
                    stack.append((a, b))
        found += inside
    return found
