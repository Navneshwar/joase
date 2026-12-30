def sorted_seat_columns(rows):
    # zip(*rows) reads the texts column by column.
    return sum(any(a >= b for a, b in zip(column, column[1:])) for column in zip(*rows))
