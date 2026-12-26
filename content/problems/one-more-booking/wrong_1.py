def one_more_booking(bookings, extra):
    start, end = extra
    before, after = [], []
    for a, b in bookings:
        if b <= start:
            before.append([a, b])
        elif a > end:
            after.append([a, b])
        else:
            # It touches the new one, so both become one longer booking.
            start, end = min(start, a), max(end, b)
    return before + [[start, end]] + after
