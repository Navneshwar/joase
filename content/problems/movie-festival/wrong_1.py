def movie_festival(movies):
    free = watched = 0
    # The film that ends first leaves the most time.
    for start, end in sorted(movies):
        if start >= free:
            watched += 1
            free = end
    return watched
