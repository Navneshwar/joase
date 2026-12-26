def stamp_and_repeat(border):
    half = len(border) // 2
    return border[:half] == border[half:]
