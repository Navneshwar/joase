def far_colour_neighbours(colours):
    last = len(colours) - 1
    # One of the two houses is always at an end of the row.
    left = next(i for i in range(last, -1, -1) if colours[i] != colours[0])
    right = next(i for i in range(last + 1) if colours[i] != colours[-1])
    return max(left, last - right)
