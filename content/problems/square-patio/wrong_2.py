def square_patio(tiles):
    low, high = 1, tiles // 2
    while low <= high:
        side = (low + high) // 2
        if side * side == tiles:
            return True
        if side * side < tiles:
            low = side + 1
        else:
            high = side - 1
    return False
