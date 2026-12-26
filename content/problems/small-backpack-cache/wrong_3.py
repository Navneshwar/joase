def small_backpack(size, steps):
    # A dictionary keeps the order of insertion: the oldest use comes first.
    backpack = {}
    results = []
    for action, key, *value in steps:
        if action == "put":
            backpack.pop(key, None)
            backpack[key] = value[0]
            if len(backpack) >= size:
                oldest = next(iter(backpack))
                del backpack[oldest]
        elif key in backpack:
            # Take it out and put it back, so it becomes the newest.
            backpack[key] = backpack.pop(key)
            results.append(backpack[key])
        else:
            results.append(-1)
    return results
