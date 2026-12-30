def sun_rain_week(days):
    rain, sun = 0, days.count("1")
    best = 0
    # The last day must stay in the right part.
    for day in days[:-1]:
        if day == "0":
            rain += 1
        else:
            sun -= 1
        best = max(best, rain + sun)
    return best
