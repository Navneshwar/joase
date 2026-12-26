def longest_good_fence(fence):
    opened = pairs = 0
    for post in fence:
        if post == "(":
            opened += 1
        elif opened:
            opened -= 1
            pairs += 1
    return 2 * pairs
