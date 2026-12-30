def warm_enough_days(days, best, diff):
    count = 0
    for temperature in days:
        if abs(temperature - best) <= diff:
            count += 1
    return count if count > 0 else -1
