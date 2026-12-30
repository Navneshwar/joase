def garden_block_sums(field, x, y):
    rows, columns = len(field), len(field[0])
    sums = []
    # Stop early enough that a whole block still fits.
    for top in range(0, rows - x + 1, x):
        for left in range(0, columns - y + 1, y):
            sums.append(sum(sum(row[left:left + y]) for row in field[top:top + x]))
    return sums
