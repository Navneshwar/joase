def turning_snail_shell(grid):
    top, bottom, left, right = 0, len(grid) - 1, 0, len(grid[0]) - 1
    path = []
    clockwise = True
    while top <= bottom and left <= right:
        ring = [(top, c) for c in range(left, right + 1)]
        ring += [(r, right) for r in range(top + 1, bottom + 1)]
        # A single row or column has no way back.
        if top < bottom and left < right:
            ring += [(bottom, c) for c in range(right - 1, left - 1, -1)]
            ring += [(r, left) for r in range(bottom - 1, top, -1)]
            if not clockwise:
                # Same start, the rest of the ring backwards.
                ring[1:] = ring[:0:-1]
        path += [grid[r][c] for r, c in ring]
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
        clockwise = not clockwise
    return path
