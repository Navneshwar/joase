def moving_van(kinds, room):
    books = 0
    for boxes, each in sorted(kinds, key=lambda kind: -kind[1]):
        take = boxes if boxes <= room else 0
        books += take * each
        room -= take
    return books
