def moving_van(kinds, room):
    books = 0
    for boxes, each in sorted(kinds, key=lambda kind: -kind[0] * kind[1]):
        take = min(boxes, room)
        books += take * each
        room -= take
    return books
