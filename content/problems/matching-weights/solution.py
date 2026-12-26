def matching_weights(plates, target):
    waiting = Counter()
    pairs = 0
    for plate in plates:
        if waiting[target - plate] > 0:
            waiting[target - plate] -= 1
            pairs += 1
        else:
            waiting[plate] += 1
    return pairs
