def cinema_row_names(row):
    name = ""
    while row:
        # The letters stand for 1 to 26 and there is no zero.
        row -= 1
        name = chr(ord("A") + row % 26) + name
        row //= 26
    return name
