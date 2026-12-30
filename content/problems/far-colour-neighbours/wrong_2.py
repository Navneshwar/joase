def far_colour_neighbours(colours):
    i, j = 0, len(colours) - 1
    while colours[i] == colours[j]:
        j -= 1
    return j
