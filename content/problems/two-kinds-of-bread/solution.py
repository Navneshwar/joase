def two_kinds_of_bread(x, y):
    # Each bread uses 3 bags, and at least 1 of each kind.
    return min(x, y, (x + y) // 3)
