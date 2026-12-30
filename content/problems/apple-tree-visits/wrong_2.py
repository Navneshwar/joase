def apple_tree_visits(apples, visits):
    apples = apples[:]
    for number in visits:
        i = number % len(apples)
        if apples[i] == 0:
            continue
        apples[i] -= min(2, apples[i])
        for side in (i - 1, i + 1):
            if 0 <= side < len(apples) and apples[side] > 0:
                apples[side] -= 1
    return apples
