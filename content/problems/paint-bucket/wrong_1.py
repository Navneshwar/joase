def paint_bucket(picture, y, x, colour):
    old = picture[y][x]
    if old == colour:
        return picture
    todo = [(y, x)]
    while todo:
        a, b = todo.pop()
        if 0 <= a < len(picture) and 0 <= b < len(picture[0]) and picture[a][b] != colour:
            picture[a][b] = colour
            todo += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
    return picture
