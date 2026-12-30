def zebra_crossing_paint(stripes):
    # Count the differences to 0101...
    wrong = sum(int(sign) != i % 2 for i, sign in enumerate(stripes))
    # Each place that is right for one pattern is wrong for the other.
    return min(wrong, len(stripes) - wrong)
