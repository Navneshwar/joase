def lonely_lighthouse(sea):
    rows = [sum(row) for row in sea]
    columns = [sum(column) for column in zip(*sea)]
    lonely = 0
    for i, row in enumerate(sea):
        for j, light in enumerate(row):
            if light and (rows[i] == 1 or columns[j] == 1):
                lonely += 1
    return lonely
