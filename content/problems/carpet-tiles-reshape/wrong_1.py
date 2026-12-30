def carpet_tiles_reshape(carpet, r, c):
    tiles = [tile for row in carpet for tile in row]
    if len(tiles) != r * c:
        return carpet
    return [tiles[i:i + c] for i in range(0, len(tiles), r)]
