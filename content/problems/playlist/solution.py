def playlist(songs):
    last = {}
    start = best = 0
    for index, song in enumerate(songs):
        # Jump past the earlier copy, but never move back.
        start = max(start, last.get(song, -1) + 1)
        last[song] = index
        best = max(best, index - start + 1)
    return best
