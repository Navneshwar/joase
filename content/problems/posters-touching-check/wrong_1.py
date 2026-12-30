def posters_touching_check(a, b):
    # The common part must have a width and a height above 0.
    width = min(a[2], b[2]) - max(a[0], b[0])
    height = min(a[3], b[3]) - max(a[1], b[1])
    return width >= 0 and height >= 0
