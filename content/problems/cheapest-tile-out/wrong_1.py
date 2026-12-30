def cheapest_tile_out(wall):
    narrow = [[t for t in row if t != min(row)] for row in wall]
    return [row for row in narrow if min(map(min, narrow)) not in row]
