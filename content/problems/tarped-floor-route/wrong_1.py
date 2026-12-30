def tarped_floor_route(floor, allowance):
    rows, cols = len(floor), len(floor[0])
    best = [[-1] * cols for _ in floor]
    best[0][0] = allowance
    queue = collections.deque([(0, 0, allowance, 0)])
    while queue:
        row, col, left, steps = queue.popleft()
        if (row, col) == (rows - 1, cols - 1):
            return steps
        for dr, dc in ((1,0), (-1,0), (0,1), (0,-1)):
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                remaining = left - floor[nr][nc]
                # Earlier arrivals with at least this allowance cover all our options.
                if remaining >= 0 and best[nr][nc] == -1:
                    best[nr][nc] = remaining
                    queue.append((nr, nc, remaining, steps + 1))
    return -1
