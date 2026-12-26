def tidy_spice_rack(rack, jar):
    row, col = 0, len(rack[0]) - 1
    while row < len(rack) and col >= 0:
        here = rack[row][col]
        if here == jar:
            return True
        if here > jar:
            # Everything below in this column is even larger.
            col -= 1
        else:
            row += 1
    return False
