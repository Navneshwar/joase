def tile_square(tiles):
    low, high = 0, tiles
    best = 0
    while low <= high:
        side = (low + high) // 2
        if side * side <= tiles:
            best = side
            low = side + 1
        else:
            high = side - 1
    return best
