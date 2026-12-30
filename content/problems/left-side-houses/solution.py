def left_side_houses(low, high):
    # (x + 1) // 2 odd numbers lie between 1 and x.
    return (high + 1) // 2 - low // 2
