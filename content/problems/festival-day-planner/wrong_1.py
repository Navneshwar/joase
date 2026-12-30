def festival_day_planner(shows):
    day = visited = 0
    for first, last in sorted(shows):
        day = max(day + 1, first) if visited else first
        if day <= last:
            visited += 1
        else:
            day -= 1
    return visited
