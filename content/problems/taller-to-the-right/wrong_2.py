def taller_to_the_right(asked, row):
    return [max((h for h in row[row.index(a):] if h > a), default=-1) for a in asked]
