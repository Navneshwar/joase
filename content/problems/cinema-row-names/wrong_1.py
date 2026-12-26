def cinema_row_names(row):
    name = ""
    while row:
        name = chr(ord("A") + row % 26) + name
        row //= 26
    return name
