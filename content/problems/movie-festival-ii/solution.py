def movie_festival_ii(movies, k):
    free = [0] * k
    watched = 0
    for start, end in sorted(movies, key=lambda movie: movie[1]):
        # Pick the member who became free last but in time.
        place = bisect_right(free, start)
        if place:
            free.pop(place - 1)
            insort(free, end)
            watched += 1
    return watched
