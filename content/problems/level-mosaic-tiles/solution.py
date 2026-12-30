def level_mosaic_tiles(tiles, step):
    heights = sorted(value for row in tiles for value in row)
    target = heights[len(heights) // 2]
    moves = 0
    for height in heights:
        distance = abs(height - target)
        if distance % step:
            return -1
        moves += distance // step
    return moves
