def wavy_hedge(bushes):
    bushes = sorted(bushes)
    for i in range(1, len(bushes) - 1, 2):
        bushes[i], bushes[i + 1] = bushes[i + 1], bushes[i]
    return bushes
