def festival_day_planner(shows):
    shows = sorted(shows)
    ends = []
    day = i = visited = 0
    while i < len(shows) or ends:
        if not ends:
            # Nothing is open, so jump to the next show.
            day = max(day, shows[i][0])
        while i < len(shows) and shows[i][0] <= day:
            heappush(ends, shows[i][1])
            i += 1
        # Visit the show that ends first.
        if heappop(ends) >= day:
            visited += 1
            day += 1
    return visited
