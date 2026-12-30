def same_size_gift_bags(boxes):
    a, b = min(boxes), max(boxes)
    # Euclid: the common divisors stay the same if you go on with the rest.
    while a:
        a, b = b % a, a
    return min(boxes)
