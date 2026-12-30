def saving_for_a_kite(t, x, y):
    days = 0
    while x <= t:
        week, weekday = divmod(days, 7)
        # Each week starts 1 higher, and each day adds 1.
        x += y + week + weekday
        days += 1
    return days
