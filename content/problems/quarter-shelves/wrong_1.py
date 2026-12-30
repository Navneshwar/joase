def quarter_shelves(labels):
    n = len(labels)
    # A run longer than a quarter must cover one of these sample positions.
    for index in (n // 4, n // 2, 3 * n // 4):
        label = labels[index]
        first = bisect.bisect_left(labels, label)
        last = first + max(0, n // 4 - 1)
        if last < n and labels[last] == label:
            return label
