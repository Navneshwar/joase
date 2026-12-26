def quilt_binding(tiles):
    rows, cols = len(tiles), len(tiles[0])
    length = 0
    for i in range(rows):
        for j in range(cols):
            if tiles[i][j]:
                length += 4
                # Each shared seam removes two exposed sides.
                if i and tiles[i-1][j]:
                    length -= 2
                if j and tiles[i][j-1]:
                    length -= 2
    return length
