def quiet_meter(readings):
    streak = total = 0
    for value in readings:
        if value == 0:
            streak += 1
            # Each suffix of this streak ends a new quiet interval here.
            total += streak
        else:
            streak = 0
    return total
