def even_odd_seats(ages):
    # A slice with step 2 takes every second seat.
    even = sorted(ages[::2])
    odd = sorted(ages[1::2], reverse=True)
    return even + odd
