def two_ink_labels(labels, pale, dark):
    best = [[0]*(dark+1) for _ in range(pale+1)]
    for label in labels:
        zeros = label.count('0')
        ones = len(label)-zeros
        for a in range(pale, zeros-1, -1):
            for b in range(dark, ones-1, -1):
                best[a][b] = max(best[a][b], 1+best[a-zeros][b-ones])
    return best[pale][dark]
