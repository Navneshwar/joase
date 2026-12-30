def turn_dominoes_same_row(top, bottom):
    fewest = inf
    # The common number must be on the first domino.
    for number in (top[0], bottom[0]):
        if all(number in pair for pair in zip(top, bottom)):
            n = len(top)
            fewest = min(fewest, n - top.count(number), n - bottom.count(number))
    return fewest if fewest < inf else -1
