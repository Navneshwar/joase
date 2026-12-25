def quarter_turn(photo):
    n = len(photo)
    for y in range(n):
        for x in range(y + 1, n):
            photo[y][x], photo[x][y] = photo[x][y], photo[y][x]
    for row in photo:
        row.reverse()
    return photo
