def tidy_one_stretch(shelf):
    start, end = 0, -1
    highest, lowest = -inf, inf
    for i, height in enumerate(shelf):
        if height <= highest:
            # A higher book stands before this one, so it must move.
            end = i
        highest = max(highest, height)
    for i in range(len(shelf) - 1, -1, -1):
        if shelf[i] > lowest:
            start = i
        lowest = min(lowest, shelf[i])
    return end - start + 1
