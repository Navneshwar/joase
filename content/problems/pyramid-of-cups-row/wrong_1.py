def pyramid_of_cups_row(n):
    row = [1]
    for _ in range(n - 1):
        # Each pair of neighbours gives one number of the next row.
        row = [1] + [a + b for a, b in zip(row, row[1:])] + [1]
    return row
