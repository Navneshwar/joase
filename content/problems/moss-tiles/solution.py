def moss_tiles(tiles, width):
    if len(tiles) < width:
        return 0
    # The first complete mat is already a candidate.
    current = best = sum(tiles[:width])
    for index in range(width, len(tiles)):
        # Replace the old left edge with the new right edge.
        current += tiles[index] - tiles[index - width]
        best = max(best, current)
    return best
