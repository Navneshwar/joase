def two_best_throws(throws):
    best = second = 0
    for throw in throws:
        if throw > best:
            best = throw
        elif throw > second:
            second = throw
    return (best - 1) * (second - 1)
