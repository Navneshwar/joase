def zebra_crossing_paint(stripes):
    return sum(a == b for a, b in zip(stripes, stripes[1:]))
