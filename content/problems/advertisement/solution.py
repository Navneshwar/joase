def advertisement(boards):
    waiting = []
    best = 0
    for i, height in enumerate(boards + [0]):
        start = i
        # A lower board ends every higher rectangle.
        while waiting and waiting[-1][1] >= height:
            start, tall = waiting.pop()
            best = max(best, tall * (i - start))
        waiting.append((start, height))
    return best
