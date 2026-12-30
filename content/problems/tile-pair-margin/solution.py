def tile_pair_margin(tiles):
    low = next_low = float("inf")
    high = next_high = 0
    for tile in tiles:
        if tile <= low:
            low, next_low = tile, low
        elif tile < next_low:
            next_low = tile
        if tile >= high:
            high, next_high = tile, high
        elif tile > next_high:
            next_high = tile
    return high * next_high - low * next_low
