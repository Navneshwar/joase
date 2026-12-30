def rain_on_the_roof_grid(roof):
    rows, columns = len(roof), len(roof[0])
    heap = [(roof[r][c], r, c) for r in range(rows) for c in range(columns) if r in (0, rows - 1) or c in (0, columns - 1)]
    seen = {(r, c) for _, r, c in heap}
    heapify(heap)
    water = 0
    while heap:
        # The lowest place of the wall decides how high water can stand behind it.
        level, r, c = heappop(heap)
        for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= a < rows and 0 <= b < columns and (a, b) not in seen:
                seen.add((a, b))
                water += max(0, level - roof[a][b])
                heappush(heap, (max(level, roof[a][b]), a, b))
    return water
