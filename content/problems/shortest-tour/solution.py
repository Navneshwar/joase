def shortest_tour(tours, days):
    tours = sorted(tours)
    running = []
    answers = {}
    i = 0
    for day in sorted(set(days)):
        while i < len(tours) and tours[i][0] <= day:
            first, last = tours[i]
            heappush(running, (last - first + 1, last))
            i += 1
        # A tour that is over can go once it is on top. Below, it does no harm.
        while running and running[0][1] < day:
            heappop(running)
        answers[day] = running[0][0] if running else -1
    return [answers[day] for day in days]
