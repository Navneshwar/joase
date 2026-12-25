def power_cut(city):
    rows = {y for y, row in enumerate(city) if 0 in row}
    columns = {x for row in city for x, lamps in enumerate(row) if lamps == 0}
    return [[0 if y in rows and x in columns else lamps for x, lamps in enumerate(row)] for y, row in enumerate(city)]
