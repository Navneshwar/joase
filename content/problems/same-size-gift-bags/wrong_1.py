def same_size_gift_bags(boxes):
    a, b = boxes[0], boxes[-1]
    # Euclid: the common divisors stay the same if you go on with the rest.
    while a:
        a, b = b % a, a
    return b
