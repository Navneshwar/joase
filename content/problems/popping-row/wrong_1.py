def popping_row(row, k):
    for c in sorted(set(row)):
        row = row.replace(c * k, "")
    return row
