def moss_tiles(tiles, width):
    if len(tiles) < width:
        return 0
    current = best = sum(tiles[:width])
    for index in range(width, len(tiles)):
        current += tiles[index] - tiles[index - width]
        best = max(best, current)
    return current
