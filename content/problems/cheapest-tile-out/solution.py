def cheapest_tile_out(wall):
    narrow = []
    for row in wall:
        smallest = min(row)
        narrow.append([tile for tile in row if tile != smallest])
    columns = []
    for column in zip(*narrow):
        smallest = min(column)
        columns.append([tile for tile in column if tile != smallest])
    # Turn the columns back into rows.
    return [list(row) for row in zip(*columns)]
