def subordinates(bosses):
    size = [0] * (len(bosses) + 2)
    # A boss always has a smaller number, so go backwards.
    for worker in range(len(bosses) + 1, 1, -1):
        size[bosses[worker - 2]] += size[worker] + 1
    return size[1:]
