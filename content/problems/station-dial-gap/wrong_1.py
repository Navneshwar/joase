def station_dial_gap(hour, minute):
    short = (hour % 12) * 30 + 0
    long = minute * 6
    gap = abs(short - long)
    return min(gap, 360 - gap)
