def two_picnic_blankets(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    first = (ax2 - ax1) * (ay2 - ay1)
    second = (bx2 - bx1) * (by2 - by1)
    # A negative width or height means that they do not touch.
    width = max(0, min(ax2, bx2) - max(ax1, bx1))
    height = max(0, min(ay2, by2) - max(ay1, by1))
    return first + second - width * height
