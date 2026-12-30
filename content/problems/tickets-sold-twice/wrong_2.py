def tickets_sold_twice(sold):
    twice = []
    for number in sold:
        seat = abs(number)
        # A minus sign at place seat - 1 means: this seat was seen before.
        if sold[seat - 1] < 0:
            twice.append(-number)
        else:
            sold[seat - 1] = -sold[seat - 1]
    return twice
