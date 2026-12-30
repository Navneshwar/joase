def sorted_seat_columns(rows):
    return sum(any(a > b for a, b in zip(row, row[1:])) for row in rows)
