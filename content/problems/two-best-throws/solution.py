def two_best_throws(throws):
    best = second = 0
    for throw in throws:
        if throw > best:
            best, second = throw, best
        elif throw > second:
            second = throw
    return (best - 1) * (second - 1)
