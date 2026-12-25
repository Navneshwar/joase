def spiral_walk(rooms):
    order = []
    top, bottom, left, right = 0, len(rooms) - 1, 0, len(rooms[0]) - 1
    while top <= bottom and left <= right:
        order += rooms[top][left:right + 1]
        order += [rooms[y][right] for y in range(top + 1, bottom + 1)]
        # With a single row or column left, there is no way back.
        if top < bottom and left < right:
            order += [rooms[bottom][x] for x in range(right - 1, left - 1, -1)]
            order += [rooms[y][left] for y in range(bottom - 1, top, -1)]
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
    return order
