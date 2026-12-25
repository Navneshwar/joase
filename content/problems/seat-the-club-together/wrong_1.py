def seat_the_club_together(table):
    n, members = len(table), sum(table)
    guests = members - sum(table[:members])
    best = guests
    for i in range(n - members):
        # Slide the block of seats once around the table.
        guests += table[i] - table[(i + members) % n]
        best = min(best, guests)
    return best
