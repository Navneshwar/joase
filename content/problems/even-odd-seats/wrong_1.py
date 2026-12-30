def even_odd_seats(ages):
    return sorted(a for a in ages if a % 2 == 0) + sorted((a for a in ages if a % 2), reverse=True)
